# cython: language_level=3
# The handout's second step: C types on the parameters and the result.


cpdef int addition(int x, int y):
    """C int + C int -> C int: wraps on overflow, takes only integers."""
    return x + y


cpdef double addition_double(double x, double y):
    """C double + C double -> C double: accepts int and float (and anything with __float__)."""
    return x + y


def total(int n):
    """sum of 0..n-1 by n calls of addition_double inside Cython: the calls are plain C calls."""
    cdef double s = 0.0
    cdef int i
    for i in range(n):
        s = addition_double(s, i)
    return s
