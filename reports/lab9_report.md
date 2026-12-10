# Lab 9 report

**Institution**  
Belarusian State University of Informatics and Radioelectronics

Faculty of Computer Systems and Networks (FCSN), POIT, group PI

**Lab 9 report**  
Course: Component-Based Programming Technologies

**Topic:** Cython: C types, `cdef`/`cpdef`, numerical integration, speeding up the heat equation

| | |
| --- | --- |
| Author | Artsem Lebiadzevich, year-2 MSc, FCSN, POIT, PI |
| Supervisor | Oleg German, PhD, Associate Professor |
| Minsk | 2026 |

---

## 1. Goal

Learn the Cython workflow (`.pyx`, `setup.py`, `cythonize`, `pyximport`) and measure what C types give: for a function call, for a loop with a function call inside (`cdef`/`cpdef`), and for a loop over a NumPy array (typed memoryviews). Find the bottleneck of a script with `cProfile` and check the result with `cython -a`.

## 2. Work done

1. [`lab9/cython_addition.pyx`](../lab9/cython_addition.pyx) (the handout's pure-Python `addition`) and [`lab9/cython_addition_typed.pyx`](../lab9/cython_addition_typed.pyx) (`cpdef int addition(int, int)`, `cpdef double addition_double(double, double)`, a loop `total(n)` inside Cython). Both stay as modules, so the difference is shown side by side.
2. [`lab9/integrate.py`](../lab9/integrate.py) (the baseline `integrate_f`) and [`lab9/integrate_cy.pyx`](../lab9/integrate_cy.pyx): four steps — compiled as is, typed loop with a Python `f`, `cdef f`, `cpdef f` (`integrate_f` is the last one).
3. [`lab9/heat.py`](../lab9/heat.py): `evolve`, `iterate`, `init_fields`, `main` of `heat_equation_simple.py` with the original parameters, the substitute `bottle.dat` (`make_bottle`), PNG pictures through Pillow, a NumPy-slices reference; [`lab9/heat_cy.pyx`](../lab9/heat_cy.pyx): `evolve` on `double[:, ::1]` with `boundscheck(False)`, `wraparound(False)`, `cdivision(True)`, and `evolve_checked` with the default directives for comparison.
4. [`lab9/setup.py`](../lab9/setup.py) (`cythonize`, `-O3`, `annotate=True`, C and HTML into `artifacts/lab9/c`) and [`lab9/build.py`](../lab9/build.py) (`ensure_built()`: build when a `.so` is missing or older than its `.pyx`); [`lab9/hello_pyx.pyx`](../lab9/hello_pyx.pyx) for `pyximport`.
5. Window `python main.py --lab 9 --gui` (three tabs: addition in four versions with timing, the integral for a chosen N, the heat field before and after in Python and in Cython; 11 cases) and `lab9/runner.py`.

Theory: [`labs_info/lab9_theory.md`](../labs_info/lab9_theory.md). Handout: `TASKS/Лаб_CythonF.docx`.

![Lab 9 window](screenshots/lab9.png)

## 3. Differences from the handout

- **`heat_equation_simple.py` and `bottle.dat` are not in the handout** (they belong to the CSC course "Python in HPC"). The script is recreated from the course's published form with the same `evolve`, `iterate`, parameters (a = 0.5, dx = dy = 0.01, 200 steps); `bottle.dat` is a substitute: a 200 × 200 field with a bottle-shaped region at 100 on a background of 0, written by `heat.make_bottle()` to `artifacts/lab9/bottle.dat` and read with `np.loadtxt`. Times are those of this substitute, not of the original file. The original draws with matplotlib; matplotlib is not in the requirements, so `write_field` uses Pillow (viridis table).
- `cpdef int addition(int x, int y)` instead of `def addition(int x, int y)`: a `def` function cannot declare a C return type; the parameters are typed in both.
- The handout's "≈ 0.666667" for `integrate_f(0.0, 2.0, 1000000)` is rounded: the left sum is 0.666665, short of 2/3 by exactly 2/N.
- Cython 3.3.2 (the handout does not name a version): a `cdef` function with a C result checks for an exception after every call, so `f` is declared `noexcept`. The `-O3` flag is passed in `setup.py`.
- Extensions are built as `lab9.<name>` from the project root (`setup.py` changes to it), so they import as `from lab9 import heat_cy`; `build_dir` and `--build-temp` keep `.c`, `.html` and `.o` in `artifacts/lab9/`, only the `.so` stays in `lab9/` (git-ignored).
- Not required, added: `evolve_checked` (what the directives change), a NumPy-slices version, the annotation scores parsed from the HTML in a test.

## 4. Results

Machine: Apple M4 Pro, macOS, Python 3.12.13, NumPy 2.5.4, Cython 3.3.2, Apple clang 21.0.0.

`python main.py --lab 9` prints:

```
built -> Cython 3.3.2, Apple clang version 21.0.0 (clang-2100.4.1.1); built cython_addition 83 KiB, cython_addition_typed 84 KiB, integrate_cy 108 KiB, heat_cy 232 KiB
addition_untyped -> addition(2, 3) = 5, (1.5, 2.5) = 4.0, ('a', 'b') = 'ab', ([1], [2]) = [1, 2], 2**40 + 1 = 1099511627777; None + 1 -> TypeError; all as in Python
addition_typed -> int: (2, 3) = 5, (1.5, 2.5) = 3, (2**31 − 1, 1) = -2147483648, 2**31 -> OverflowError, ('a', 'b') -> TypeError; double: (1.5, 2.5) = 4.0, (0.1, 0.2) = 0.30000000000000004
addition_speed -> 1,000,000 calls from a Python loop, ns per call (loop alone 6): Python 23, Cython untyped 20, Cython int 21; the loop inside Cython (total, 10,000,000 calls): 0.62 ns
integrate_values -> integrate_f(0.0, 2.0, 1,000,000) = 0.666665 in all five versions (max spread 0.0e+00); exact 2/3 = 0.666667, error -2.0e-06 = −2/N
integrate_speed -> N = 1,000,000: Python 51.9 ms (x1); Cython, no types 45.9 ms (x1); Cython, typed loop, def f 38.7 ms (x1); Cython, cdef f 529 µs (x98); Cython, cpdef f 529 µs (x98); cpdef at N = 100,000,000: 53.1 ms
cdef_vs_cpdef -> module.f_cdef -> AttributeError: module 'lab9.integrate_cy' has no attribute 'f_cdef'; f_cpdef(1.5) = 0.75 from Python at 20 ns (def f 39, Python f 43); inside a Cython loop cdef 0.53 ns, cpdef 0.53 ns per point
heat_profile -> 20 steps, 0.45 s: evolve 0.45 s = 99.3% in 20 calls (23 ms each); reading bottle.dat 0.4%, rendering the picture 0.3%
heat_speed -> 200x200 grid, 200 steps: Python loops 4776.0 ms, Cython 4.2 ms, Cython, default directives 4.3 ms, NumPy slices 23.5 ms; Python/Cython x1148; max |Δ| Cython 1.3e-13, NumPy 0.0e+00; largest change of a cell 79.6
heat_annotation -> artifacts/lab9/c/lab9/heat_cy.html (52 KiB): body of evolve scores 0, of evolve_checked 11
pyximport_import -> import pyximport -> from lab9 import hello_pyx compiled and imported in 1.0 s: 'Hello, Easy Way!', binary artifacts/lab9/pyximport/lib.macosx-11.0-arm64-cpython-312/lab9/hello_pyx.cpython-312-darwin.so
```

**Task 1.** The untyped `addition` behaves exactly as in Python (numbers, strings, lists, `TypeError` for `None + 1`) and costs the same, 21 vs 23 ns per call from a Python loop: the call and the boxing dominate. With `int` the arguments are C ints: `(1.5, 2.5)` gives 3, `(2**31 − 1, 1)` wraps to −2147483648, `2**31` raises `OverflowError`, `('a', 'b')` raises `TypeError`. `double` takes ints and floats. A call to a `cpdef` function from inside Cython is a C call: 0.62 ns.

**Task 2.** N = 10⁶ rectangles on [0, 2], best of 5 (3 for Python):

| Version | Time | Against Python |
| --- | --- | --- |
| Python `integrate_f` | 51.9 ms | 1 |
| Cython, same source, no types | 45.9 ms | 1.1 |
| Cython, typed loop, `f` is a Python `def` | 38.7 ms | 1.3 |
| Cython, `cdef f` | 0.529 ms | 98 |
| Cython, `cpdef f` | 0.529 ms | 98 |

Types alone give 1.3 times while `f` stays a Python function; removing the call gives 98 times. `cdef f` cannot be called from Python (`AttributeError: module 'lab9.integrate_cy' has no attribute 'f_cdef'`); `cpdef f` can (`f_cpdef(1.5) = 0.75`, 20 ns, a Python `f` takes 43 ns) and costs the same inside Cython (0.53 ns per point). 10⁸ points take 53 ms.

**Task 3.** `python -m cProfile -s cumtime -m lab9.heat` (the pure-Python script, 200 steps):

```
200 steps in 4.69 s, pictures in ./artifacts/lab9
         130218 function calls (127184 primitive calls) in 4.805 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
    135/1    0.000    0.000    4.805    4.805 {built-in method builtins.exec}
        1    0.000    0.000    4.805    4.805 <frozen runpy>:201(run_module)
        1    0.000    0.000    4.804    4.804 <frozen runpy>:65(_run_code)
        1    0.000    0.000    4.804    4.804 heat.py:1(<module>)
        1    0.000    0.000    4.689    4.689 heat.py:149(main)
        1    0.000    0.000    4.670    4.670 heat.py:63(iterate)
      200    4.670    0.023    4.670    0.023 heat.py:32(evolve)
       13    0.000    0.000    0.200    0.015 __init__.py:1(<module>)
    164/9    0.001    0.000    0.127    0.014 <frozen importlib._bootstrap>:1349(_find_and_load)
    164/9    0.000    0.000    0.127    0.014 <frozen importlib._bootstrap>:1304(_find_and_load_unlocked)
```

`evolve` is 4.67 s of 4.81 s: 97%, 200 calls of 23 ms (in a 20-step profile: 99.3%; reading `bottle.dat` 0.4%, drawing 0.3%). After moving it to Cython:

| 200 steps, 200 × 200 grid | Time | Against Python | max abs difference from Python |
| --- | --- | --- | --- |
| Python loops (`heat.evolve`) | 4776 ms | 1 | 0 |
| Cython, `double[:, ::1]`, no checks | 4.2 ms | 1148 | 1.3·10⁻¹³ |
| Cython, default directives | 4.3 ms | 1110 | 1.3·10⁻¹³ |
| NumPy slices | 23.5 ms | 203 | 0 |

The target of the handout, 20 s → under 0.1 s, is met on the ratio and in absolute time: 4.8 s → 4.2 ms (this machine is faster than the course's, hence 4.8 s instead of 20 s). The directives change almost nothing here (4.2 vs 4.3 ms): the speed comes from the C types and the compiled loop. The `cython -a` page (`artifacts/lab9/c/lab9/heat_cy.html`) shows score 0 on every line of the `evolve` loop and up to 11 in `evolve_checked`.

| Initial field | After 200 steps (Cython) |
| --- | --- |
| ![](lab9/heat_000.png) | ![](lab9/heat_200.png) |

**pyximport.** `import pyximport; pyximport.install(...); from lab9 import hello_pyx` compiled and imported `hello_pyx.pyx` in 1.0 s.

| View | Picture |
| --- | --- |
| Window, tab "Heat equation": Python and Cython fields, 11/11 cases | [lab9.png](screenshots/lab9.png) |
| Tab "Integral" | [lab9_integral.png](screenshots/lab9_integral.png) |
| Tab "Addition" | [lab9_addition.png](screenshots/lab9_addition.png) |

Tests: `python -m unittest tests.test_lab9` — 12 tests, OK (4.7 s including the first build).

## 5. Conclusions

Cython gives nothing for free: compiling untyped Python code gains 10%, a typed loop that still calls a Python function 30%. The large gains come from removing Python objects and calls from the hot loop: `cdef`/`cpdef` for `f` (98 times) and typed memoryviews for the array (1148 times, a 4.8 s run in 4.2 ms, equal to the Python result up to 1.3·10⁻¹³). The profile shows where to type (`evolve`, 97%), the annotation confirms that the loop is pure C. C types also change semantics: an `int` cuts floats and wraps at 2³¹, so they belong where the data is known. A vectorized NumPy version is 203 times faster than the loops without a compiler, but 5.6 times slower than the Cython loop.

## 6. Control questions

1. **What does Cython do, and what is `setup.py` for?**  
   It translates `.pyx` into C; `cythonize` does it, `build_ext --inplace` compiles the C into a `.so` that `import` loads.

2. **What do C types change in `addition`?**  
   The arguments become C ints: floats are cut, big integers raise `OverflowError`, strings `TypeError`, the sum wraps at 2³¹. Called from Python, the speed is the same (20 ns); called from Cython it is a C call.

3. **`def`, `cdef` and `cpdef`?**  
   `def` is a Python function; `cdef` a C function invisible to Python; `cpdef` a C function with a Python wrapper. `cdef` if only Cython calls it, `cpdef` if Python too.

4. **Why is a typed loop with a Python `f` slow?**  
   Each point boxes a `double`, calls a Python function and unboxes the result: 1.3 times against 98 with `cdef f`.

5. **What do `boundscheck(False)` and `wraparound(False)` turn off?**  
   The index range check and negative-index handling; a wrong index becomes undefined behaviour instead of `IndexError`.

6. **How to find what to optimize?**  
   `cProfile` shows the function (`evolve`, 97%), `cython -a` shows the lines that still call Python.
