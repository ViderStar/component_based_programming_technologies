"""Checkable scenarios of Lab 9: Cython addition, numerical integration, the heat equation, pyximport."""

from __future__ import annotations

import cProfile
import pstats
import re
import shutil
import subprocess
import sys
import sysconfig
import time
from collections.abc import Callable

import numpy as np

from configs.cfg import PROJECT_ROOT
from lab9 import build, heat, integrate

EXACT = 2 / 3  # the integral of x² − x over [0, 2]: 8/3 − 2
N_INTEGRATE = 1_000_000
PYXIMPORT_DIR = build.ARTIFACTS_DIR / "lab9" / "pyximport"


def best_of(function: Callable[[], object], repeat: int = 5) -> float:
    """The shortest of `repeat` runs, in seconds."""
    times = []
    for _ in range(repeat):
        started = time.perf_counter()
        function()
        times.append(time.perf_counter() - started)
    return min(times)


def outcome(function: Callable, *args) -> str:
    """repr of the result or 'ExceptionName' of the error."""
    try:
        return repr(function(*args))
    except Exception as exc:
        return type(exc).__name__


def _ms(seconds: float) -> str:
    return f"{seconds * 1000:.1f} ms" if seconds >= 0.001 else f"{seconds * 1e6:.0f} µs"


def python_addition(x, y):
    return x + y


# Build ---------------------------------------------------------------------------------------------------------------


def built() -> str:
    """Cython compiles the four .pyx files with the C compiler of Python; setup.py is lab9/setup.py."""
    import Cython

    build.ensure_built()
    compiler = (sysconfig.get_config_var("CC") or "cc").split()[0]
    banner = subprocess.run([compiler, "--version"], capture_output=True, text=True).stdout.splitlines()
    sizes = ", ".join(f"{name} {build.binary(name).stat().st_size / 1024:.0f} KiB" for name in build.NAMES)
    return f"Cython {Cython.__version__}, {banner[0] if banner else compiler}; built {sizes}"


# Task 1: addition ---------------------------------------------------------------------------------------------------


def addition_untyped() -> str:
    """The pure-Python source compiled as is behaves exactly like Python: numbers, strings, lists."""
    untyped = build.load("cython_addition").addition
    samples = [(2, 3), (1.5, 2.5), ("a", "b"), ([1], [2]), (2**40, 1), (None, 1)]
    for sample in samples:
        if outcome(untyped, *sample) != outcome(python_addition, *sample):
            raise AssertionError(f"untyped Cython differs from Python on {sample}")
    return (
        f"addition(2, 3) = {untyped(2, 3)}, (1.5, 2.5) = {untyped(1.5, 2.5)}, ('a', 'b') = {untyped('a', 'b')!r}, "
        f"([1], [2]) = {untyped([1], [2])}, 2**40 + 1 = {untyped(2**40, 1)}; None + 1 -> {outcome(untyped, None, 1)}; all as in Python"
    )


def addition_typed() -> str:
    """With `int` the arguments become C ints: floats are cut, big integers overflow, strings are refused."""
    typed = build.load("cython_addition_typed")
    if typed.addition(2, 3) != 5 or typed.addition_double(2, 3) != 5.0:
        raise AssertionError("typed addition of small integers")
    truncated = outcome(typed.addition, 1.5, 2.5)
    if truncated not in ("3", "TypeError"):
        raise AssertionError(f"int addition(1.5, 2.5) = {truncated}")
    wrapped = typed.addition(2**31 - 1, 1)
    if wrapped != -(2**31):
        raise AssertionError(f"int overflow gave {wrapped}")
    if outcome(typed.addition, 2**31, 0) != "OverflowError" or outcome(typed.addition, "a", "b") != "TypeError":
        raise AssertionError("an out-of-range int or a str is accepted by the C int")
    if typed.addition_double(1.5, 2.5) != 4.0 or typed.addition_double(0.1, 0.2) != 0.1 + 0.2:
        raise AssertionError("double addition")
    return (
        f"int: (2, 3) = 5, (1.5, 2.5) = {truncated}, (2**31 − 1, 1) = {wrapped}, 2**31 -> {outcome(typed.addition, 2**31, 0)}, "
        f"('a', 'b') -> {outcome(typed.addition, 'a', 'b')}; double: (1.5, 2.5) = 4.0, (0.1, 0.2) = {typed.addition_double(0.1, 0.2)}"
    )


def addition_speed(calls: int = 1_000_000) -> str:
    """Calls from a Python loop cost about the same in all three (the call itself dominates); inside Cython a call is a C call."""
    untyped = build.load("cython_addition").addition
    typed = build.load("cython_addition_typed")

    def loop(function) -> Callable[[], None]:
        def run() -> None:
            for i in range(calls):
                function(i, 1)

        return run

    def empty() -> None:
        for _ in range(calls):
            pass

    base = best_of(empty) / calls * 1e9
    python_ns = best_of(loop(python_addition)) / calls * 1e9
    untyped_ns = best_of(loop(untyped)) / calls * 1e9
    typed_ns = best_of(loop(typed.addition)) / calls * 1e9
    inside = 10 * calls
    inside_ns = best_of(lambda: typed.total(inside)) / inside * 1e9
    if typed.total(1000) != 1000 * 999 / 2:
        raise AssertionError("total() is not the sum 0..n-1")
    if inside_ns * 5 > python_ns:
        raise AssertionError(f"a call inside Cython ({inside_ns:.2f} ns) is not much cheaper than from Python ({python_ns:.1f} ns)")
    return (
        f"{calls:,} calls from a Python loop, ns per call (loop alone {base:.0f}): Python {python_ns:.0f}, Cython untyped {untyped_ns:.0f}, "
        f"Cython int {typed_ns:.0f}; the loop inside Cython (total, {inside:,} calls): {inside_ns:.2f} ns"
    )


# Task 2: integration ------------------------------------------------------------------------------------------------


def _integrators() -> list[tuple[str, Callable]]:
    cy = build.load("integrate_cy")
    return [
        ("Python", integrate.integrate_f),
        ("Cython, no types", cy.integrate_untyped),
        ("Cython, typed loop, def f", cy.integrate_typed),
        ("Cython, cdef f", cy.integrate_cdef),
        ("Cython, cpdef f", cy.integrate_cpdef),
    ]


def integrate_values(n: int = N_INTEGRATE) -> str:
    """The five versions give the same sum; the left sum of N rectangles is short of 2/3 by 2/N."""
    values = {name: function(0.0, 2.0, n) for name, function in _integrators()}
    reference = values["Python"]
    for name, value in values.items():
        if abs(value - reference) > 1e-9:
            raise AssertionError(f"{name}: {value} differs from Python {reference}")
    error = reference - EXACT
    if abs(error + 2 / n) > 1e-9:  # the left sum of an increasing f is short by (f(b) − f(a))·dx/2 = 2/N
        raise AssertionError(f"left-rectangle error {error} is not −2/N")
    cy = build.load("integrate_cy")
    if cy.integrate_f(0.0, 2.0, n) != values["Cython, cpdef f"]:
        raise AssertionError("integrate_f is not the cpdef version")
    return f"integrate_f(0.0, 2.0, {n:,}) = {reference:.6f} in all five versions (max spread {max(values.values()) - min(values.values()):.1e}); exact 2/3 = {EXACT:.6f}, error {error:.1e} = −2/N"


def integrate_speed(n: int = N_INTEGRATE) -> str:
    """Seconds for N = 10^6 rectangles, best of 5 (3 for the Python baseline), and the factor against the baseline."""
    seconds = {name: best_of(lambda f=function: f(0.0, 2.0, n), 3 if name == "Python" else 5) for name, function in _integrators()}
    base = seconds["Python"]
    table = "; ".join(f"{name} {_ms(value)} (x{base / value:.0f})" for name, value in seconds.items())
    if seconds["Cython, cpdef f"] * 20 > base or seconds["Cython, cdef f"] * 20 > base:
        raise AssertionError(f"the typed version is not 20 times faster than Python: {table}")
    if seconds["Cython, cdef f"] > seconds["Cython, typed loop, def f"]:
        raise AssertionError("cdef f is not faster than a Python f called from a typed loop")
    cy = build.load("integrate_cy")
    big = 10**8
    return f"N = {n:,}: {table}; cpdef at N = {big:,}: {_ms(best_of(lambda: cy.integrate_f(0.0, 2.0, big), 3))}"


def cdef_vs_cpdef() -> str:
    """cdef f exists only for Cython code; cpdef f is the same C function with a Python wrapper."""
    cy = build.load("integrate_cy")
    if hasattr(cy, "f_cdef"):
        raise AssertionError("a cdef function is visible from Python")
    try:
        cy.f_cdef(1.5)
    except AttributeError as exc:
        refused = str(exc)
    else:
        raise AssertionError("f_cdef(1.5) was called from Python")
    if cy.f_cpdef(1.5) != 0.75 or cy.f_def(1.5) != 0.75 or integrate.f(1.5) != 0.75:
        raise AssertionError("f(1.5) must be 0.75")
    n = 100_000
    from_python = {"def f": cy.f_def, "cpdef f": cy.f_cpdef, "Python f": integrate.f}
    ns = {name: best_of(lambda f=function: [f(1.5) for _ in range(n)], 3) / n * 1e9 for name, function in from_python.items()}
    inside_cdef = best_of(lambda: cy.integrate_cdef(0.0, 2.0, 10**7)) / 10**7 * 1e9
    inside_cpdef = best_of(lambda: cy.integrate_cpdef(0.0, 2.0, 10**7)) / 10**7 * 1e9
    return (
        f"module.f_cdef -> AttributeError: {refused}; f_cpdef(1.5) = 0.75 from Python at {ns['cpdef f']:.0f} ns "
        f"(def f {ns['def f']:.0f}, Python f {ns['Python f']:.0f}); inside a Cython loop cdef {inside_cdef:.2f} ns, cpdef {inside_cpdef:.2f} ns per point"
    )


# Task 3: heat equation ----------------------------------------------------------------------------------------------

_RUNS: dict[tuple[int, int], dict[str, tuple[np.ndarray, float]]] = {}


def initial_field(n: int = heat.SIZE) -> np.ndarray:
    """bottle.dat read with np.loadtxt (200 x 200); other sizes are made in memory for the tests."""
    if n == heat.SIZE:
        return heat.init_fields(heat.ensure_bottle())[0]
    return heat.make_bottle(n)


def heat_runs(steps: int = heat.TIMESTEPS, n: int = heat.SIZE) -> dict[str, tuple[np.ndarray, float]]:
    """name -> (final field, seconds) for the four evolve functions; computed once per (n, steps)."""
    key = (n, steps)
    if key not in _RUNS:
        cy = build.load("heat_cy")
        field = initial_field(n)
        _RUNS[key] = {
            "Python loops": heat.run(heat.evolve, field, steps),
            "Cython": heat.run(cy.evolve, field, steps),
            "Cython, default directives": heat.run(cy.evolve_checked, field, steps),
            "NumPy slices": heat.run(heat.evolve_numpy, field, steps),
        }
        for name in ("Cython", "Cython, default directives", "NumPy slices"):  # the timing of the first call includes warm-up
            _RUNS[key][name] = (_RUNS[key][name][0], min(heat.run(_function(name), field, steps)[1] for _ in range(5)))
    return _RUNS[key]


def _function(name: str) -> Callable:
    cy = build.load("heat_cy")
    return {"Cython": cy.evolve, "Cython, default directives": cy.evolve_checked, "NumPy slices": heat.evolve_numpy}[name]


def heat_profile(steps: int = 20, n: int = heat.SIZE) -> str:
    """cProfile of the original script's work (read the field, iterate, write a picture): evolve takes nearly all the time."""
    profiler = cProfile.Profile()
    profiler.enable()
    field = heat.init_fields(heat.ensure_bottle())[0] if n == heat.SIZE else heat.make_bottle(n)
    field0 = field.copy()
    heat.iterate(field, field0, heat.A, heat.DX, heat.DY, steps)
    heat.render(field)
    profiler.disable()
    stats = pstats.Stats(profiler)
    total = stats.total_tt
    rows = sorted(stats.stats.items(), key=lambda item: item[1][3], reverse=True)  # by cumulative time
    evolve_row = next(row for key, row in rows if key[2] == "evolve")
    share = evolve_row[3] / total
    if share < 0.9 or evolve_row[0] != steps:
        raise AssertionError(f"evolve is {share:.0%} of the run in {evolve_row[0]} calls")
    rest = {key[2]: row[3] / total for key, row in rows if key[2] in ("init_fields", "render")}
    return (
        f"{steps} steps, {total:.2f} s: evolve {evolve_row[3]:.2f} s = {share:.1%} in {evolve_row[0]} calls ({evolve_row[3] / steps * 1000:.0f} ms each); "
        f"reading bottle.dat {rest.get('init_fields', 0):.1%}, rendering the picture {rest.get('render', 0):.1%}"
    )


def heat_speed(steps: int = heat.TIMESTEPS, n: int = heat.SIZE, pictures: bool = True) -> str:
    """The Cython evolve gives the field of the Python loops (max |Δ|) and is far faster; pictures of the start and the end."""
    runs = heat_runs(steps, n)
    python_field, python_s = runs["Python loops"]
    delta = float(np.abs(runs["Cython"][0] - python_field).max())
    delta_numpy = float(np.abs(runs["NumPy slices"][0] - python_field).max())
    if delta > 1e-9 or delta_numpy > 1e-9:
        raise AssertionError(f"fields differ: Cython {delta}, NumPy {delta_numpy}")
    change = float(np.abs(python_field - initial_field(n)).max())
    if change < 1:
        raise AssertionError("the field did not diffuse")
    cython_s = runs["Cython"][1]
    if cython_s * 50 > python_s:
        raise AssertionError(f"Cython {cython_s:.3f} s is not 50 times faster than Python {python_s:.3f} s")
    if pictures:
        heat.write_field(initial_field(n), heat.DATA_DIR / "heat_000.png")
        heat.write_field(runs["Cython"][0], heat.DATA_DIR / f"heat_{steps:03d}.png")
    parts = ", ".join(f"{name} {_ms(seconds)}" for name, (_field, seconds) in runs.items())
    return (
        f"{n}x{n} grid, {steps} steps: {parts}; Python/Cython x{python_s / cython_s:.0f}; "
        f"max |Δ| Cython {delta:.1e}, NumPy {delta_numpy:.1e}; largest change of a cell {change:.1f}"
    )


def annotation_scores(name: str) -> dict[str, int]:
    """function -> the highest `cython -a` score among the lines of its body (0 = pure C, 100+ = full of Python calls)."""
    page = build.annotation(name).read_text()
    scores = {int(number): int(score) for score, number in re.findall(r'<pre class="cython line score-(\d+)"[^>]*>(?:\+|&#xA0;)<span class="">(\d+)</span>', page)}
    lines = (build.LAB_DIR / f"{name}.pyx").read_text().splitlines()
    starts = [(index + 1, re.match(r"(?:def|cpdef|cdef)\s+(?:\w+\s+)?(\w+)\(", line).group(1)) for index, line in enumerate(lines) if re.match(r"(?:def|cpdef|cdef)\s+(?:\w+\s+)?\w+\(", line)]
    out = {}
    for (start, function), following in zip(starts, starts[1:] + [(len(lines) + 1, "")]):
        body = [scores[number] for number in range(start + 1, following[0]) if number in scores]
        out[function] = max(body, default=0)
    return out


def heat_annotation() -> str:
    """`cython -a`: the loop of evolve has no Python interaction (score 0); with default directives the index checks show up."""
    build.ensure_built()
    scores = annotation_scores("heat_cy")
    if scores["evolve"] != 0 or scores["evolve_checked"] == 0:
        raise AssertionError(f"annotation scores {scores}")
    size = build.annotation("heat_cy").stat().st_size / 1024
    return f"{build.annotation('heat_cy').relative_to(PROJECT_ROOT)} ({size:.0f} KiB): body of evolve scores {scores['evolve']}, of evolve_checked {scores['evolve_checked']}"


# pyximport ----------------------------------------------------------------------------------------------------------


def pyximport_import() -> str:
    """The handout's easy way: pyximport compiles hello_pyx.pyx at the first import, in a fresh interpreter."""
    shutil.rmtree(PYXIMPORT_DIR, ignore_errors=True)
    code = (
        "import pyximport, sys; pyximport.install(build_dir=sys.argv[1], language_level=3)\n"
        "from lab9 import hello_pyx\n"
        "hello_pyx.say_hello('Easy Way'); print(hello_pyx.__file__)"
    )
    started = time.perf_counter()
    done = subprocess.run([sys.executable, "-c", code, str(PYXIMPORT_DIR)], capture_output=True, text=True, cwd=PROJECT_ROOT)
    elapsed = time.perf_counter() - started
    lines = done.stdout.splitlines()
    if done.returncode != 0 or not lines or lines[0] != "Hello, Easy Way!":
        raise AssertionError(done.stderr[-600:] or done.stdout)
    if not lines[-1].endswith((".so", ".pyd")) or str(PYXIMPORT_DIR) not in lines[-1]:
        raise AssertionError(f"the module was not compiled into {PYXIMPORT_DIR}: {lines[-1]}")
    return f"import pyximport -> from lab9 import hello_pyx compiled and imported in {elapsed:.1f} s: {lines[0]!r}, binary {lines[-1].replace(str(PROJECT_ROOT) + '/', '')}"
