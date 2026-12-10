"""The 2D heat equation of Lab 9: the pure Python baseline (heat_equation_simple.py of the CSC course "Python in HPC").

The handout points to heat_equation_simple.py and bottle.dat of that course but does not ship them. This module recreates
the script (evolve, iterate, init_fields, main with the same parameters) and a bottle-shaped initial field of the same
200 x 200 size. matplotlib is replaced by Pillow in write_field, so the picture is a PNG written without it.
The compiled evolve is in heat_cy.pyx.

    python -m lab9.heat                      # pure Python, as the original script
    python -m cProfile -s cumtime -m lab9.heat
"""

from __future__ import annotations

import time
from collections.abc import Callable
from pathlib import Path

import numpy as np
from PIL import Image

from configs.cfg import ARTIFACTS_DIR

DATA_DIR = ARTIFACTS_DIR / "lab9"
BOTTLE = DATA_DIR / "bottle.dat"
SIZE = 200
A, DX, DY, TIMESTEPS = 0.5, 0.01, 0.01, 200  # the parameters of the original main()
HOT = 100.0

Evolve = Callable[..., None]


def evolve(u, u_previous, a, dt, dx2, dy2):
    """Explicit time evolution (the original, loops in Python).

    u: new temperature field, u_previous: previous field, a: diffusion constant, dt: time step,
    dx2, dy2: grid spacings squared. u_previous is overwritten with u at the end.
    """
    n, m = u.shape
    for i in range(1, n - 1):
        for j in range(1, m - 1):
            u[i, j] = u_previous[i, j] + a * dt * (
                (u_previous[i + 1, j] - 2 * u_previous[i, j] + u_previous[i - 1, j]) / dx2
                + (u_previous[i, j + 1] - 2 * u_previous[i, j] + u_previous[i, j - 1]) / dy2
            )
    u_previous[:] = u[:]


def evolve_numpy(u, u_previous, a, dt, dx2, dy2):
    """The same step by slices: a reference to compare with, not part of the handout."""
    c = u_previous[1:-1, 1:-1]
    u[1:-1, 1:-1] = c + a * dt * (
        (u_previous[2:, 1:-1] - 2 * c + u_previous[:-2, 1:-1]) / dx2
        + (u_previous[1:-1, 2:] - 2 * c + u_previous[1:-1, :-2]) / dy2
    )
    u_previous[:] = u[:]


def time_step(a: float = A, dx: float = DX, dy: float = DY) -> float:
    dx2, dy2 = dx**2, dy**2
    return dx2 * dy2 / (2 * a * (dx2 + dy2))


def iterate(field, field0, a, dx, dy, timesteps, image_interval=None, evolve_step: Evolve = evolve, prefix: str = "heat"):
    dx2 = dx**2
    dy2 = dy**2
    dt = time_step(a, dx, dy)
    for m in range(1, timesteps + 1):
        evolve_step(field, field0, a, dt, dx2, dy2)
        if image_interval and m % image_interval == 0:
            write_field(field, DATA_DIR / f"{prefix}_{m:03d}.png")


def init_fields(filename):
    """The initial temperature field from a file, and a copy for the previous time step."""
    field = np.loadtxt(filename)
    field0 = field.copy()
    return field, field0


# The substitute of bottle.dat -------------------------------------------------------------------------------------


def make_bottle(n: int = SIZE) -> np.ndarray:
    """A bottle (lip, neck, shoulder, body with rounded bottom) at HOT on a cold background, n x n."""
    field = np.zeros((n, n))
    centre = (n - 1) / 2
    columns = np.abs(np.arange(n) - centre)
    for row in range(n):
        t = row / n
        if 0.08 <= t < 0.12:
            half = 0.10 * n  # lip
        elif 0.12 <= t < 0.32:
            half = 0.06 * n  # neck
        elif 0.32 <= t < 0.48:
            blend = (1 - np.cos(np.pi * (t - 0.32) / 0.16)) / 2  # smooth shoulder
            half = (0.06 + (0.225 - 0.06) * blend) * n
        elif 0.48 <= t < 0.92:
            half = 0.225 * n
            if t >= 0.84:  # rounded bottom corners, radius 0.08 n
                radius, depth = 0.08 * n, (t - 0.84) * n
                half -= radius - np.sqrt(max(radius**2 - depth**2, 0.0))
        else:
            continue
        field[row, columns < half] = HOT
    return field


def ensure_bottle(path: Path = BOTTLE) -> Path:
    """Write the substitute bottle.dat (200 x 200, one row per line) if it is not there yet."""
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savetxt(path, make_bottle(), fmt="%.1f")
    return path


# Pictures without matplotlib ----------------------------------------------------------------------------------------

_VIRIDIS = np.array([(68, 1, 84), (59, 82, 139), (33, 145, 140), (94, 201, 98), (253, 231, 37)], dtype=float)


def render(field: np.ndarray, vmin: float = 0.0, vmax: float = HOT, scale: int = 2) -> Image.Image:
    """The field as a viridis picture (rows down), enlarged `scale` times without smoothing."""
    t = np.clip((np.asarray(field) - vmin) / (vmax - vmin), 0.0, 1.0) * (len(_VIRIDIS) - 1)
    low = np.minimum(t.astype(int), len(_VIRIDIS) - 2)
    frac = (t - low)[..., None]
    rgb = _VIRIDIS[low] * (1 - frac) + _VIRIDIS[low + 1] * frac
    image = Image.fromarray(rgb.round().astype(np.uint8), "RGB")
    return image.resize((image.width * scale, image.height * scale), Image.NEAREST)


def write_field(field, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    render(field).save(path)
    return path


# Runs -----------------------------------------------------------------------------------------------------------------


def run(evolve_step: Evolve, field: np.ndarray, steps: int = TIMESTEPS) -> tuple[np.ndarray, float]:
    """steps explicit steps from a copy of `field`: the final field and the seconds spent."""
    u = np.ascontiguousarray(field, dtype=np.float64).copy()
    u_previous = u.copy()
    started = time.perf_counter()
    iterate(u, u_previous, A, DX, DY, steps, evolve_step=evolve_step)
    return u, time.perf_counter() - started


def main(input_file=None, a=A, dx=DX, dy=DY, timesteps=TIMESTEPS, image_interval=4000):
    field, field0 = init_fields(input_file or ensure_bottle())
    write_field(field, DATA_DIR / "heat_000.png")
    iterate(field, field0, a, dx, dy, timesteps, image_interval)
    write_field(field, DATA_DIR / f"heat_{timesteps:03d}.png")
    return field


if __name__ == "__main__":
    started = time.perf_counter()
    main()
    print(f"{TIMESTEPS} steps in {time.perf_counter() - started:.2f} s, pictures in {DATA_DIR}")
