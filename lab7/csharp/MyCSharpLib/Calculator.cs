// Lab 7: a class library called from Python through pythonnet (lab7/bridge.py).

using System.Globalization;

namespace MyCSharpLib
{
    public class Calculator
    {
        public string Owner { get; set; }

        public int Calls { get; private set; }

        public Calculator(string owner)
        {
            Owner = owner;
        }

        public int Add(int a, int b)
        {
            Calls++;
            return a + b;
        }

        public double[] MultiplyArray(double[] numbers, double factor)
        {
            Calls++;
            for (int i = 0; i < numbers.Length; i++)
                numbers[i] *= factor;
            return numbers;
        }

        // two overloads: pythonnet picks one by the Python type, or Describe.Overloads[Double](7) picks it by hand
        public string Describe(int x) => $"int {x}";

        // invariant culture: the CLR inside Python takes the user's locale, and ru-RU would print 2,5
        public string Describe(double x) => string.Create(CultureInfo.InvariantCulture, $"double {x}");

        public static string Runtime => $".NET {Environment.Version} in process {Environment.ProcessId}";

        // an error crosses the boundary as a Python exception
        public double Divide(double a, double b) =>
            b == 0 ? throw new DivideByZeroException("division by zero in C#") : a / b;
    }
}
