// Lab 7: C# runs Python in two ways from the handout.
//
//   PythonHost embed     Python.NET: CPython inside this process (NumPy, a scope with Python code, the Iris model)
//   PythonHost process   System.Diagnostics.Process: python script.py '<json>' and JSON back from stdout
//   PythonHost           both; add --json for one JSON object instead of text
//
// Environment (lab7/dotnet.py sets it): PYTHONNET_PYDLL = libpython3.x, PYTHONHOME = the base Python,
// PYTHONPATH = site-packages of the venv + the project root, LAB7_PYTHON and LAB7_SCRIPT for the process way.

using System.Diagnostics;
using System.Globalization;
using System.Text;
using System.Text.Json;
using Python.Runtime;

static class Program
{
    static int Main(string[] args)
    {
        CultureInfo.DefaultThreadCurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        bool json = args.Contains("--json");
        string mode = args.FirstOrDefault(a => !a.StartsWith("--")) ?? "both";

        var report = new Dictionary<string, object?>();
        if (mode is "embed" or "both")
            report["embed"] = Embed(json);
        if (mode is "process" or "both")
            report["process"] = ViaProcess(json);
        if (json)
            Console.WriteLine(JsonSerializer.Serialize(report));
        return 0;
    }

    // ------------------------------------------------------------------ Python.NET

    static Dictionary<string, object?> Embed(bool quiet)
    {
        var result = new Dictionary<string, object?>();
        // the path to libpython: python310.dll on Windows, libpython3.12.dylib on macOS, libpython3.12.so on Linux
        Runtime.PythonDLL = Environment.GetEnvironmentVariable("PYTHONNET_PYDLL")
            ?? throw new InvalidOperationException("set PYTHONNET_PYDLL to libpython (lab7/dotnet.py does it)");
        result["python_dll"] = Path.GetFileName(Runtime.PythonDLL);

        var clock = Stopwatch.StartNew();
        PythonEngine.Initialize();
        result["init_ms"] = clock.Elapsed.TotalMilliseconds;
        try
        {
            using (Py.GIL())  // every touch of Python objects holds the GIL
            {
                dynamic sys = Py.Import("sys");
                result["python"] = ((string)sys.version).Split(' ')[0];
                result["in_process"] = Environment.ProcessId == (int)Py.Import("os").InvokeMethod("getpid").As<int>();

                // 1. a third-party library: NumPy
                dynamic np = Py.Import("numpy");
                dynamic array = np.array(new float[] { 1.0f, 2.0f, 3.0f });
                result["numpy_mean"] = (double)np.mean(array);
                result["numpy"] = (string)np.__version__;

                // 2. any Python code in a scope, a variable read back
                using (PyModule scope = Py.CreateScope())
                {
                    scope.Exec(@"
def greet(name, count):
    return f'Hello, {name}! ' * count

result = greet('C#', 2)
");
                    result["greet"] = scope.Get<string>("result").Trim();
                }

                // 3. the project's own module: the Iris network through onnxruntime of Python
                clock.Restart();
                using (PyModule scope = Py.CreateScope())
                {
                    scope.Exec(@"
from lab7 import iris
probabilities = iris.softmax(iris.predict_logits([[6.7, 3.0, 5.2, 2.3]]))[0].tolist()
name = iris.CLASS_NAMES[probabilities.index(max(probabilities))]
");
                    PyObject list = scope.Get("probabilities");
                    var probabilities = new List<double>();
                    for (int i = 0; i < list.Length(); i++)
                        probabilities.Add(list[i].As<double>());
                    result["iris_probabilities"] = probabilities;
                    result["iris_name"] = scope.Get<string>("name");
                }
                result["iris_ms"] = clock.Elapsed.TotalMilliseconds;

                // 4. a Python exception arrives as PythonException
                try
                {
                    PythonEngine.Exec("1 / 0");
                }
                catch (PythonException error)
                {
                    result["python_error"] = $"{error.Type.Name}: {error.Message}";
                }
            }
        }
        finally
        {
            try
            {
                PythonEngine.Shutdown();
            }
            catch (Exception error)  // older pythonnet needs BinaryFormatter here, which .NET 9+ no longer has
            {
                result["shutdown"] = error.GetType().Name;
            }
        }
        if (!quiet)
        {
            Console.WriteLine($"[Python.NET] {result["python_dll"]}, Python {result["python"]} inside .NET {Environment.Version}, init {result["init_ms"]:F0} ms");
            Console.WriteLine($"  NumPy {result["numpy"]} mean: {result["numpy_mean"]}");
            Console.WriteLine($"  scope: {result["greet"]}");
            Console.WriteLine($"  lab7.iris for 6.7 3.0 5.2 2.3: {result["iris_name"]} ({result["iris_ms"]:F0} ms)");
            Console.WriteLine($"  caught {result["python_error"]}");
        }
        return result;
    }

    // ------------------------------------------------------------------ Process

    static Dictionary<string, object?> ViaProcess(bool quiet)
    {
        string python = Environment.GetEnvironmentVariable("LAB7_PYTHON") ?? "python3";
        string script = Environment.GetEnvironmentVariable("LAB7_SCRIPT") ?? "script.py";
        var result = new Dictionary<string, object?> { ["python"] = python };

        var timings = new List<double>();
        string? output = null;
        for (int i = 0; i < 3; i++)
        {
            var clock = Stopwatch.StartNew();
            var (code, stdout, _) = RunPython(python, script, JsonSerializer.Serialize(new { numbers = new[] { 10, 20, 30 } }));
            timings.Add(clock.Elapsed.TotalMilliseconds);
            if (code != 0)
                throw new InvalidOperationException($"script.py exited with {code}");
            output = stdout.Trim();
        }
        result["answer"] = JsonSerializer.Deserialize<JsonElement>(output!);
        result["ms_per_call"] = timings;

        // malformed JSON: Python fails, C# keeps running and reads the traceback from stderr
        var (badCode, _, errors) = RunPython(python, script, "{numbers: [1, 2]}");
        result["error_exit_code"] = badCode;
        result["error"] = errors.Trim().Split('\n').Last();

        if (!quiet)
        {
            Console.WriteLine($"[Process] {python} {Path.GetFileName(script)}");
            Console.WriteLine($"  answer from Python: {output}");
            Console.WriteLine($"  per call: {string.Join(", ", timings.Select(t => $"{t:F0} ms"))} (a new interpreter each time)");
            Console.WriteLine($"  bad JSON: exit {badCode}, {result["error"]}");
        }
        return result;
    }

    static (int Code, string Stdout, string Stderr) RunPython(string python, string script, string jsonArg)
    {
        var startInfo = new ProcessStartInfo
        {
            FileName = python,
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
            CreateNoWindow = true,
            StandardOutputEncoding = Encoding.UTF8,
            StandardErrorEncoding = Encoding.UTF8,
        };
        // ArgumentList quotes each argument itself: no manual escaping of the JSON quotes
        startInfo.ArgumentList.Add(script);
        startInfo.ArgumentList.Add(jsonArg);
        // these point at the base Python for embedding; the venv interpreter must find its own prefix
        startInfo.Environment.Remove("PYTHONHOME");
        startInfo.Environment.Remove("PYTHONPATH");

        using var process = Process.Start(startInfo)!;
        // read stderr in parallel: a full stderr pipe would block the child while we wait on stdout
        Task<string> errors = process.StandardError.ReadToEndAsync();
        string output = process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        return (process.ExitCode, output, errors.Result);
    }
}
