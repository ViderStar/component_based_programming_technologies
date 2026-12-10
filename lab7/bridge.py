"""Python calls .NET through Python.NET (`clr`): standard classes and our own MyCSharpLib.dll.

`pythonnet.load("coreclr")` must run before the first `import clr`, and only once per process; on macOS
and Linux there is no .NET Framework, so coreclr is the only choice. The runtime is taken from the
same `dotnet` root that builds the C# projects.
"""

from __future__ import annotations

import os
import sys

from lab7 import dotnet

_LOADED = False


def load_runtime() -> str:
    """Start CoreCLR inside this Python process (once) and return its description."""
    global _LOADED
    if not _LOADED:
        from pythonnet import load

        root = str(dotnet.require())
        # clr_loader 0.3.1 takes dotnet_root but lists runtimes without it (PATH, DOTNET_ROOT,
        # /usr/local/share/dotnet), so the SDK in tools/dotnet is announced through the environment too
        os.environ["DOTNET_ROOT"] = root
        load("coreclr", dotnet_root=root)
        _LOADED = True
    import clr  # noqa: F401  (after load() the module is bound to CoreCLR)
    from System import Environment  # type: ignore[import-not-found]
    from System.Runtime.InteropServices import RuntimeInformation  # type: ignore[import-not-found]

    return f"{RuntimeInformation.FrameworkDescription} (CoreCLR {Environment.Version}) in Python process {os.getpid()}"


def standard_library() -> dict[str, object]:
    """The handout's example 1: System.DateTime, System.Math, List<string>."""
    load_runtime()
    import clr  # noqa: F401  (the module of pythonnet; after load() it is bound to CoreCLR)
    from System import DateTime, Environment, Math, String  # type: ignore[import-not-found]
    from System.Collections.Generic import List  # type: ignore[import-not-found]

    items = List[String]()
    items.Add("first item")
    items.Add("second item")
    return {
        "now": DateTime.Now.ToString("dd.MM.yyyy HH:mm"),
        "sqrt_144": Math.Sqrt(144),
        "list_type": items.GetType().ToString(),
        "items": [item for item in items],
        "count": items.Count,
        "dotnet": str(Environment.Version),
        "same_process": Environment.ProcessId == os.getpid(),
    }


def calculator(owner: str = "Artem") -> dict[str, object]:
    """The handout's example 2: our Calculator from MyCSharpLib.dll."""
    dll = dotnet.build("MyCSharpLib")
    load_runtime()
    folder = str(dll.parent)
    if folder not in sys.path:
        sys.path.append(folder)  # pythonnet looks for assemblies on sys.path
    import clr

    clr.AddReference("MyCSharpLib")  # the name without .dll
    from MyCSharpLib import Calculator  # type: ignore[import-not-found]
    from System import DivideByZeroException, Double  # type: ignore[import-not-found]

    calc = Calculator(owner)
    total = calc.Add(15, 27)
    scaled = list(calc.MultiplyArray([1.5, 2.0, 3.5], 10.0))  # a Python list becomes double[]
    # pythonnet picks the overload by the Python type; .Overloads[...] picks it by hand
    # (the handout's calc.Describe[int](7) is the syntax for generic type parameters, not overloads)
    overloads = (calc.Describe(5), calc.Describe(2.5), calc.Describe.Overloads[Double](7))
    try:
        calc.Divide(1.0, 0.0)
        error = "no exception"
    except DivideByZeroException as exc:  # the .NET exception is raised in Python with its own type
        error = f"{type(exc).__name__}: {exc.Message}"
    return {
        "owner": calc.Owner,
        "add": total,
        "multiply": scaled,
        "overloads": overloads,
        "calls": calc.Calls,
        "error": error,
        "runtime": Calculator.Runtime,
        "assembly": dll.name,
    }
