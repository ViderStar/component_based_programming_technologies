from __future__ import annotations

import unittest

from lab9 import build, cases, heat, integrate


class Lab9AdditionTests(unittest.TestCase):
    def test_untyped_is_python(self) -> None:
        self.assertIn("all as in Python", cases.addition_untyped())

    def test_typed_is_c(self) -> None:
        typed = build.load("cython_addition_typed")
        self.assertEqual(typed.addition(2, 3), 5)
        self.assertEqual(typed.addition(2**31 - 1, 1), -(2**31))  # C int wraps
        with self.assertRaises(OverflowError):
            typed.addition(2**31, 0)
        with self.assertRaises(TypeError):
            typed.addition("a", "b")
        self.assertEqual(typed.addition_double(1.5, 2), 3.5)
        self.assertEqual(typed.total(1000), 499500.0)

    def test_report_text(self) -> None:
        self.assertIn("(2**31 − 1, 1) = -2147483648", cases.addition_typed())


class Lab9IntegrateTests(unittest.TestCase):
    def test_all_versions_agree(self) -> None:
        self.assertIn("all five versions", cases.integrate_values(100_000))
        self.assertAlmostEqual(integrate.integrate_f(0.0, 2.0, 100_000), 2 / 3, places=4)

    def test_cdef_hidden_cpdef_visible(self) -> None:
        cy = build.load("integrate_cy")
        self.assertFalse(hasattr(cy, "f_cdef"))
        self.assertEqual(cy.f_cpdef(1.5), 0.75)
        self.assertAlmostEqual(cy.integrate_f(0.0, 2.0, 1_000_000), 2 / 3, places=5)
        self.assertIn("AttributeError", cases.cdef_vs_cpdef())

    def test_typed_is_faster(self) -> None:
        self.assertIn("cpdef at N", cases.integrate_speed(200_000))


class Lab9HeatTests(unittest.TestCase):
    N, STEPS = 48, 10

    def test_bottle_substitute(self) -> None:
        field = heat.make_bottle()
        self.assertEqual(field.shape, (200, 200))
        self.assertEqual(set(field.ravel()), {0.0, heat.HOT})
        self.assertEqual(heat.init_fields(heat.ensure_bottle())[0].shape, (200, 200))

    def test_cython_equals_python(self) -> None:
        cy = build.load("heat_cy")
        field = heat.make_bottle(self.N)
        python_field, _ = heat.run(heat.evolve, field, self.STEPS)
        cython_field, _ = heat.run(cy.evolve, field, self.STEPS)
        numpy_field, _ = heat.run(heat.evolve_numpy, field, self.STEPS)
        self.assertLess(abs(python_field - cython_field).max(), 1e-9)
        self.assertLess(abs(python_field - numpy_field).max(), 1e-9)
        self.assertGreater(abs(python_field - field).max(), 1.0)  # the heat really spread

    def test_cases_on_a_small_grid(self) -> None:
        self.assertIn("max |Δ|", cases.heat_speed(self.STEPS, self.N, pictures=False))
        self.assertIn("evolve", cases.heat_profile(self.STEPS, self.N))

    def test_annotation_and_picture(self) -> None:
        self.assertIn("body of evolve scores 0", cases.heat_annotation())
        image = heat.render(heat.make_bottle(20))
        self.assertEqual(image.size, (40, 40))


class Lab9ImportTests(unittest.TestCase):
    def test_pyximport(self) -> None:
        self.assertIn("Hello, Easy Way!", cases.pyximport_import())

    def test_stale_detection(self) -> None:
        build.ensure_built()
        self.assertEqual(build.stale(), [])


if __name__ == "__main__":
    unittest.main()
