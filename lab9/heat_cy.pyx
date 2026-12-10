# cython: language_level=3
# evolve() of heat.py with typed memoryviews: the handout's third step.

import cython


@cython.boundscheck(False)  # no index checks: the loops stay inside 1..n-2 by construction
@cython.wraparound(False)   # no negative indices
@cython.cdivision(True)     # dx2 and dy2 are not tested for zero, as in C
def evolve(double[:, ::1] u, double[:, ::1] u_previous, double a, double dt, double dx2, double dy2):
    """One explicit step: u is the new field, u_previous the old one (overwritten with u at the end)."""
    cdef Py_ssize_t n = u.shape[0]
    cdef Py_ssize_t m = u.shape[1]
    cdef Py_ssize_t i, j
    for i in range(1, n - 1):
        for j in range(1, m - 1):
            u[i, j] = u_previous[i, j] + a * dt * (
                (u_previous[i + 1, j] - 2 * u_previous[i, j] + u_previous[i - 1, j]) / dx2
                + (u_previous[i, j + 1] - 2 * u_previous[i, j] + u_previous[i, j - 1]) / dy2
            )
    u_previous[:, :] = u


def evolve_checked(double[:, ::1] u, double[:, ::1] u_previous, double a, double dt, double dx2, double dy2):
    """The same code with the default directives: bounds checks, negative-index handling, division checks."""
    cdef Py_ssize_t n = u.shape[0]
    cdef Py_ssize_t m = u.shape[1]
    cdef Py_ssize_t i, j
    for i in range(1, n - 1):
        for j in range(1, m - 1):
            u[i, j] = u_previous[i, j] + a * dt * (
                (u_previous[i + 1, j] - 2 * u_previous[i, j] + u_previous[i - 1, j]) / dx2
                + (u_previous[i, j + 1] - 2 * u_previous[i, j] + u_previous[i, j - 1]) / dy2
            )
    u_previous[:, :] = u
