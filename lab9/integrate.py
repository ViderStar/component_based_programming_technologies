"""Numerical integration of f(x) = x² − x: the pure Python baseline of Lab 9 (the handout's integrate_f)."""

from __future__ import annotations


def f(x):
    return x**2 - x


def integrate_f(a, b, N):
    """Left Riemann sum of f on [a, b] with N rectangles."""
    s = 0
    dx = (b - a) / N
    for i in range(N):
        s += f(a + i * dx)
    return s * dx
