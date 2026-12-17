"""Tests for vector field primitives."""
import unittest
from fields import GridVectorField, constant_field, validate_velocity


class TestConstantField(unittest.TestCase):
    def test_constant(self):
        f = constant_field(2.0, -1.0)
        self.assertEqual(f(0, 10, 20), (2.0, -1.0))
        self.assertEqual(f(100, -5, 3), (2.0, -1.0))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            constant_field(float("nan"), 0)
        f = constant_field(1, 0)
        with self.assertRaises(ValueError):
            f(float("inf"), 0, 0)


class TestGridVectorField(unittest.TestCase):
    def setUp(self):
        # 2x2 grid, spacing 10 m, origin at (0,0), cell centres
        # For bilinear: node indices map to centres at (5,5),(15,5),(5,15),(15,15)
        self.field = GridVectorField(
            u_grid=((1.0, 2.0), (3.0, 4.0)),
            v_grid=((0.0, -1.0), (0.5, -0.5)),
            spacing_m=10.0,
            origin_xy=(0.0, 0.0),
            sample_mode="cell_centre",
            interpolation="bilinear",
            source="fixture",
            license="original",
        )
        self.nearest = GridVectorField(
            u_grid=((1.0, 2.0), (3.0, 4.0)),
            v_grid=((0.0, -1.0), (0.5, -0.5)),
            spacing_m=10.0,
            origin_xy=(0.0, 0.0),
            sample_mode="cell_centre",
            interpolation="nearest",
            source="fixture",
            license="original",
        )

    def test_shape(self):
        self.assertEqual(self.field.shape, (2, 2))

    def test_sample_centres_bilinear(self):
        # Exact node centres should return node values
        self.assertEqual(self.field.sample(5, 5), (1.0, 0.0))
        self.assertEqual(self.field.sample(15, 5), (2.0, -1.0))
        self.assertEqual(self.field.sample(5, 15), (3.0, 0.5))
        self.assertEqual(self.field.sample(15, 15), (4.0, -0.5))

    def test_bilinear_midpoint(self):
        # Midpoint between (5,5)=1 and (15,5)=2 -> u=1.5; v between 0 and -1 -> -0.5
        u, v = self.field.sample(10, 5)
        self.assertAlmostEqual(u, 1.5)
        self.assertAlmostEqual(v, -0.5)
        # Centre of the four nodes
        u, v = self.field.sample(10, 10)
        self.assertAlmostEqual(u, 2.5)
        self.assertAlmostEqual(v, -0.25)

    def test_nearest_centres(self):
        self.assertEqual(self.nearest.sample(5, 5), (1.0, 0.0))
        self.assertEqual(self.nearest.sample(15, 15), (4.0, -0.5))

    def test_call_interface(self):
        self.assertEqual(self.field(0.0, 5, 5), (1.0, 0.0))
        self.assertEqual(self.field(999.0, 15, 15), (4.0, -0.5))

    def test_outside(self):
        with self.assertRaises(ValueError):
            self.field.sample(-100, 0)
        with self.assertRaises(ValueError):
            self.field.sample(5, 50)
        with self.assertRaises(ValueError):
            self.nearest.sample(-100, 0)

    def test_invalid_construction(self):
        with self.assertRaises(ValueError):
            GridVectorField((), (), 10)
        with self.assertRaises(ValueError):
            GridVectorField(((1,),), ((1, 2),), 10)
        with self.assertRaises(ValueError):
            GridVectorField(((float("nan"),),), ((0,),), 10)
        with self.assertRaises(ValueError):
            GridVectorField(((1,),), ((0,),), 0)
        with self.assertRaises(ValueError):
            GridVectorField(((1,),), ((0,),), 10, interpolation="cubic")

    def test_corner_mode_nearest(self):
        f = GridVectorField(
            u_grid=((10.0, 20.0), (30.0, 40.0)),
            v_grid=((0.0, 0.0), (0.0, 0.0)),
            spacing_m=10.0,
            origin_xy=(0.0, 0.0),
            sample_mode="corner",
            interpolation="nearest",
            source="fixture",
            license="original",
        )
        self.assertEqual(f.sample(0, 0), (10.0, 0.0))
        self.assertEqual(f.sample(10, 10), (40.0, 0.0))


class TestValidateVelocity(unittest.TestCase):
    def test_ok(self):
        self.assertEqual(validate_velocity(1.5, -2.0), (1.5, -2.0))

    def test_bad(self):
        with self.assertRaises(ValueError):
            validate_velocity(float("nan"), 0)


if __name__ == "__main__":
    unittest.main()
