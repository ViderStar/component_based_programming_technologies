# Lab 9: Cython: C types, cdef/cpdef, the heat equation

## Terms

| Term | Meaning |
| --- | --- |
| Cython | a compiler of a Python superset to C; the C file is compiled into an extension module (`.so` / `.pyd`) that `import` loads like any module |
| `.pyx` | Cython source; valid Python is valid Cython, C types are added on top |
| `setup.py` + `cythonize` | `cythonize([...])` turns `.pyx` into `.c`; `python setup.py build_ext --inplace` compiles the module next to the source |
| `pyximport` | an import hook: `pyximport.install()` compiles a `.pyx` at the first `import`; no `setup.py`, no compiler flags |
| `cdef int x` | a variable of a C type: no Python object, no reference counting, no type checks in the loop |
| `def f(int x)` | a Python-callable function with a C-typed parameter: the argument is converted at the call (`float` → `int` cuts, a big int raises `OverflowError`, a `str` raises `TypeError`) |
| `cdef f(...)` | a C function: fast, but invisible to Python (`module.f` → `AttributeError`) |
| `cpdef f(...)` | a C function plus a Python wrapper of the same name: C call inside Cython, normal call from Python |
| `noexcept` | a `cdef` function with a C result does not check for a Python exception after each call (Cython 3 checks by default) |
| memoryview `double[:, ::1]` | a typed view of a NumPy array: C-speed `u[i, j]`; `::1` says the last axis is contiguous |
| `boundscheck(False)` | no index range check; an index outside the array is undefined behaviour, not `IndexError` |
| `wraparound(False)` | no negative-index handling (`u[-1]`) |
| `cdivision(True)` | C division: no zero check, no Python sign rule |
| `cython -a` / `annotate=True` | an HTML page: each line is yellow in proportion to its Python-API calls (score 0 = pure C) |
| `cProfile` | the deterministic profiler of the standard library; `python -m cProfile -s cumtime script.py` |

## Build

```
cython_addition.pyx ── cythonize ──► cython_addition.c ── C compiler ──► cython_addition.cpython-312-darwin.so ── import
lab9/setup.py: Extension("lab9.<name>", ["lab9/<name>.pyx"], -O3), annotate=True, build_dir=artifacts/lab9/c
python lab9/setup.py build_ext --inplace     # the .so lands in lab9/, C and HTML in artifacts/lab9/c
python -m lab9.build                         # the same if a .so is missing or older than its .pyx (cases and window call it)
```

## Task 1: types on `addition`

Without types the compiled `x + y` still calls `PyNumber_Add` on objects: strings and lists work, the speed is that of Python (21 vs 23 ns per call from a Python loop). With `int` the arguments are C ints:

| Call | untyped | `int x, int y` | `double x, double y` |
| --- | --- | --- | --- |
| `(2, 3)` | 5 | 5 | 5.0 |
| `(1.5, 2.5)` | 4.0 | 3 (cut to 1 + 2) | 4.0 |
| `(2³¹−1, 1)` | 2147483648 | −2147483648 (C wrap) | 2147483648.0 |
| `(2³¹, 0)` | 2147483648 | `OverflowError` | 2147483648.0 |
| `('a', 'b')` | `'ab'` | `TypeError` | `TypeError` |

A call from Python costs the same in all versions (call, argument parsing, result boxing dominate: 20–23 ns). The gain appears when the caller is Cython too: 10⁷ calls of a `cpdef` function in a Cython loop take 0.62 ns each.

## Task 2: `integrate_f` and `cdef` / `cpdef`

The left sum of N rectangles, `s += f(a + i*dx)`, short of the exact 2/3 by 2/N (0.666665 for N = 10⁶; the handout's "≈ 0.666667" is rounded).

| Version (N = 10⁶, Apple M4 Pro) | Time | Against Python |
| --- | --- | --- |
| Python `integrate_f` | 51.9 ms | 1 |
| the same source compiled, no types | 45.9 ms | 1.1 |
| typed `a, b, N, s, dx, i`, `f` is a Python `def` | 38.7 ms | 1.3 |
| typed loop, `cdef double f(double) noexcept` | 0.53 ms | 98 |
| typed loop, `cpdef double f(double) noexcept` | 0.53 ms | 98 |

Types alone do little while `f` is a Python function: each point boxes a `double`, calls the function and unboxes the result. `cdef`/`cpdef` remove the call. Use `cdef` if only Cython calls `f`; `cpdef` if Python must call it too (from Python `f_cpdef(1.5)` costs 20 ns, a Python `f` 43 ns; inside the Cython loop both cost 0.53 ns per point).

## Task 3: the heat equation

Explicit scheme on a grid, a = 0.5, dx = dy = 0.01, dt = dx²dy² / (2a(dx² + dy²)) = 5·10⁻⁵ (so a·dt/dx² = 0.25, stable):

u[i,j] ← u[i,j] + a·dt·((u[i+1,j] − 2u[i,j] + u[i−1,j])/dx² + (u[i,j+1] − 2u[i,j] + u[i,j−1])/dy²).

The handout names `heat_equation_simple.py` and `bottle.dat` of the CSC course "Python in HPC" without shipping them: `lab9/heat.py` recreates the script, `make_bottle()` draws a bottle (lip, neck, shoulder, body with rounded bottom; 100 inside, 0 outside, 200 × 200) into `artifacts/lab9/bottle.dat`, a substitute with the original's size, not its values.

Steps of the handout:

1. `python -m cProfile -s cumtime -m lab9.heat`: `evolve` 4.67 s of 4.81 s (97%), 200 calls of 23 ms; reading the file and drawing are under 1%.
2. `evolve` moves to `heat_cy.pyx` with `double[:, ::1]` arguments and `@cython.boundscheck(False)`, `@cython.wraparound(False)` (and `cdivision`).
3. `cython -a`: in `evolve` every line of the loop scores 0; the same body with the default directives scores up to 11 (index checks).

| 200 steps, 200 × 200 | Time | Against Python | max abs difference from Python |
| --- | --- | --- | --- |
| Python loops | 4.78 s | 1 | 0 |
| Cython, typed memoryviews, no checks | 4.2 ms | 1148 | 1.3·10⁻¹³ |
| Cython, default directives | 4.3 ms | 1110 | 1.3·10⁻¹³ |
| NumPy slices (not in the handout) | 23.5 ms | 203 | 0 |

The handout expects 20 s → under 0.1 s on the CSC machine; here 4.8 s → 4.2 ms. The difference 1.3·10⁻¹³ is rounding: most likely clang fuses multiply and add (not checked; the NumPy version, which rounds like Python, differs by 0). On this machine the checks cost almost nothing (4.2 vs 4.3 ms), so the speed comes from the C types and the loop, not from the directives.

## `pyximport`

`import pyximport; pyximport.install(build_dir=...); from lab9 import hello_pyx` compiles `hello_pyx.pyx` at the import (1.0 s) and loads it. No `setup.py`, no flags (`-O3`, `annotate`) unless passed to `install`; good for a quick test, not for a package.
