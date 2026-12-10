# cython: language_level=3
# Four steps from the baseline of integrate.py. The result is the same left Riemann sum of x² − x.


# 1. The baseline source compiled as is: no types, f is a Python function.
def f_untyped(x):
    return x**2 - x


def integrate_untyped(a, b, N):
    s = 0
    dx = (b - a) / N
    for i in range(N):
        s += f_untyped(a + i * dx)
    return s * dx


# 2. C types in the loop, but f is still a Python function: every call boxes and unboxes a double.
def f_def(x):
    return x**2 - x


def integrate_typed(double a, double b, int N):
    cdef double s = 0.0
    cdef double dx = (b - a) / N
    cdef int i
    for i in range(N):
        s += f_def(a + i * dx)
    return s * dx


# 3. cdef: a C function; Python cannot see it (there is no attribute f_cdef in the module).
cdef double f_cdef(double x) noexcept:
    return x**2 - x


def integrate_cdef(double a, double b, int N):
    cdef double s = 0.0
    cdef double dx = (b - a) / N
    cdef int i
    for i in range(N):
        s += f_cdef(a + i * dx)
    return s * dx


# 4. cpdef: the same C function plus a Python wrapper, so f_cpdef(1.5) also works from Python.
cpdef double f_cpdef(double x) noexcept:
    return x**2 - x


def integrate_cpdef(double a, double b, int N):
    cdef double s = 0.0
    cdef double dx = (b - a) / N
    cdef int i
    for i in range(N):
        s += f_cpdef(a + i * dx)
    return s * dx


def integrate_f(double a, double b, int N):
    """The handout's name: the final version, with cpdef f."""
    return integrate_cpdef(a, b, N)
