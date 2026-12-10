// Lab 7: the Iris network trained in PyTorch (lab7/iris.py) runs in .NET through ONNX Runtime.
//
//   IrisOnnxInference                          the handout's flower 5.1 3.5 1.4 0.2 (Iris Setosa)
//   IrisOnnxInference 6.7 3.0 5.2 2.3          any flower, raw centimetres
//   IrisOnnxInference --batch iris_test.json   the held-out rows in one Run: accuracy, cross-entropy, timings
//   options: --model iris_model.onnx --scaler iris_scaler.json --json

using System.Diagnostics;
using System.Globalization;
using System.Text.Json;
using Microsoft.ML.OnnxRuntime;
using Microsoft.ML.OnnxRuntime.Tensors;

static class Program
{
    static readonly string[] ClassNames = { "Iris Setosa", "Iris Versicolor", "Iris Virginica" };

    static int Main(string[] args)
    {
        // "F2" would print 0,52 under a Russian locale; JSON and the Python side expect a dot
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;

        var options = Options.Parse(args);
        var clock = Stopwatch.StartNew();
        using var model = new IrisModel(options.Model, options.Scaler);  // heavy: create once, reuse for every call
        double sessionMs = clock.Elapsed.TotalMilliseconds;

        if (options.Batch is not null)
            return Batch(model, options, sessionMs);

        float[] flower = options.Flower ?? new[] { 5.1f, 3.5f, 1.4f, 0.2f };
        clock.Restart();
        float[] logits = model.Predict(new[] { flower })[0];
        double runMs = clock.Elapsed.TotalMilliseconds;
        float[] probabilities = Softmax(logits);
        int predicted = ArgMax(logits);

        if (options.Json)
        {
            Console.WriteLine(JsonSerializer.Serialize(new
            {
                input = flower,
                scaled = model.Scaler.Transform(flower),
                logits,
                probabilities,
                predicted,
                name = ClassNames[predicted],
                model.InputName,
                model.OutputName,
                session_ms = sessionMs,
                run_ms = runMs,
                runtime = Environment.Version.ToString(),
            }));
            return 0;
        }
        Console.WriteLine($"Input (cm): [{string.Join(", ", flower.Select(x => x.ToString("F1")))}]");
        Console.WriteLine($"Raw outputs (logits): [{string.Join(", ", logits.Select(x => x.ToString("F2")))}]");
        Console.WriteLine($"Probabilities: [{string.Join(", ", probabilities.Select(x => x.ToString("P1")))}]");
        Console.WriteLine($"Predicted class: {predicted} ({ClassNames[predicted]})");
        Console.WriteLine($"Session {sessionMs:F1} ms, Run {runMs:F2} ms, .NET {Environment.Version}");
        return 0;
    }

    static int Batch(IrisModel model, Options options, double sessionMs)
    {
        using var file = JsonDocument.Parse(File.ReadAllText(options.Batch!));
        float[][] rows = file.RootElement.GetProperty("x").EnumerateArray()
            .Select(row => row.EnumerateArray().Select(v => v.GetSingle()).ToArray()).ToArray();
        int[] labels = file.RootElement.GetProperty("y").EnumerateArray().Select(v => v.GetInt32()).ToArray();

        // one Run for the whole batch: the exported graph has a dynamic batch_size axis
        var clock = Stopwatch.StartNew();
        float[][] logits = model.Predict(rows);
        double batchMs = clock.Elapsed.TotalMilliseconds;
        int[] predicted = logits.Select(ArgMax).ToArray();
        double accuracy = predicted.Zip(labels).Count(pair => pair.First == pair.Second) / (double)labels.Length;
        double crossEntropy = logits.Zip(labels).Average(pair => -Math.Log(Softmax(pair.First)[pair.Second]));

        // the handout's performance note in numbers: a reused session against a new session per call
        const int Repeats = 200;
        clock.Restart();
        for (int i = 0; i < Repeats; i++)
            model.Predict(new[] { rows[i % rows.Length] });
        double warmUs = clock.Elapsed.TotalMicroseconds / Repeats;
        const int ColdRepeats = 10;
        clock.Restart();
        for (int i = 0; i < ColdRepeats; i++)
        {
            using var fresh = new IrisModel(options.Model, options.Scaler);
            fresh.Predict(new[] { rows[i % rows.Length] });
        }
        double coldUs = clock.Elapsed.TotalMicroseconds / ColdRepeats;

        if (options.Json)
        {
            Console.WriteLine(JsonSerializer.Serialize(new
            {
                rows = rows.Length,
                logits,
                predicted,
                accuracy,
                cross_entropy = crossEntropy,
                session_ms = sessionMs,
                batch_run_ms = batchMs,
                reused_session_us = warmUs,
                new_session_us = coldUs,
                runtime = Environment.Version.ToString(),
            }));
            return 0;
        }
        Console.WriteLine($"{rows.Length} rows in one Run ({batchMs:F2} ms): accuracy {accuracy:P0}, cross-entropy {crossEntropy:F4}");
        Console.WriteLine($"one row: {warmUs:F0} µs with the session reused, {coldUs:F0} µs with a new session per call");
        return 0;
    }

    static float[] Softmax(float[] logits)
    {
        float max = logits.Max();
        double[] e = logits.Select(x => Math.Exp(x - max)).ToArray();
        double sum = e.Sum();
        return e.Select(x => (float)(x / sum)).ToArray();
    }

    static int ArgMax(float[] values) => Array.IndexOf(values, values.Max());
}

/// <summary>InferenceSession + the scaler of the training set: what C# must reproduce from Python.</summary>
sealed class IrisModel : IDisposable
{
    readonly InferenceSession _session;
    public Scaler Scaler { get; }
    public string InputName { get; }
    public string OutputName { get; }

    public IrisModel(string modelPath, string scalerPath)
    {
        _session = new InferenceSession(modelPath);
        Scaler = Scaler.Load(scalerPath);
        InputName = _session.InputMetadata.Keys.Single();   // "input", the input_names of the export
        OutputName = _session.OutputMetadata.Keys.Single(); // "output"
    }

    public float[][] Predict(float[][] flowers)
    {
        int n = flowers.Length;
        var data = new float[n * 4];
        for (int i = 0; i < n; i++)
            Scaler.Transform(flowers[i]).CopyTo(data, i * 4);
        var inputTensor = new DenseTensor<float>(data, new[] { n, 4 });  // [batch_size, features], float32 as in Python
        var inputs = new List<NamedOnnxValue> { NamedOnnxValue.CreateFromTensor(InputName, inputTensor) };
        using IDisposableReadOnlyCollection<DisposableNamedOnnxValue> results = _session.Run(inputs);
        float[] flat = results.First(r => r.Name == OutputName).AsTensor<float>().ToArray();
        return Enumerable.Range(0, n).Select(i => flat[(i * 3)..(i * 3 + 3)]).ToArray();
    }

    public void Dispose() => _session.Dispose();
}

/// <summary>StandardScaler of scikit-learn: (x − mean) / scale with the numbers saved at training.</summary>
sealed record Scaler(float[] Mean, float[] Scale)
{
    public static Scaler Load(string path)
    {
        using var json = JsonDocument.Parse(File.ReadAllText(path));
        float[] Read(string name) => json.RootElement.GetProperty(name).EnumerateArray().Select(v => v.GetSingle()).ToArray();
        return new Scaler(Read("mean"), Read("scale"));
    }

    public float[] Transform(float[] x) => x.Select((v, i) => (v - Mean[i]) / Scale[i]).ToArray();
}

sealed class Options
{
    public string Model = Path.Combine(AppContext.BaseDirectory, "iris_model.onnx");
    public string Scaler = Path.Combine(AppContext.BaseDirectory, "iris_scaler.json");
    public string? Batch;
    public float[]? Flower;
    public bool Json;

    public static Options Parse(string[] args)
    {
        var options = new Options();
        var numbers = new List<float>();
        for (int i = 0; i < args.Length; i++)
        {
            switch (args[i])
            {
                case "--model": options.Model = args[++i]; break;
                case "--scaler": options.Scaler = args[++i]; break;
                case "--batch": options.Batch = args[++i]; break;
                case "--json": options.Json = true; break;
                default: numbers.Add(float.Parse(args[i], CultureInfo.InvariantCulture)); break;
            }
        }
        if (numbers.Count is not (0 or 4))
            throw new ArgumentException($"a flower is 4 numbers, got {numbers.Count}");
        options.Flower = numbers.Count == 4 ? numbers.ToArray() : null;
        return options;
    }
}
