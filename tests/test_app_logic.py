import unittest

from app import (
    capacity_for_radius,
    capacity_status,
    delivery_points,
    precision_bonus,
    within_delivery_zone,
    wind_displacement,
)


class CapacityTests(unittest.TestCase):
    def test_conservative_chart_lookup_boundaries(self):
        expected = {
            49: (50, 20_000),
            74: (75, 13_000),
            75: (75, 13_000),
            76: (100, 9_000),
            150: (150, 5_500),
            151: (None, None),
        }
        for radius, result in expected.items():
            with self.subTest(radius=radius):
                self.assertEqual(capacity_for_radius(radius), result)

    def test_capacity_warning_and_overload_boundaries_at_74_feet(self):
        expected = {
            11_699: ("safe", 13_000),
            11_700: ("warning", 13_000),
            12_000: ("warning", 13_000),
            13_000: ("warning", 13_000),
            13_001: ("overload", 13_000),
            14_000: ("overload", 13_000),
        }
        for weight, result in expected.items():
            with self.subTest(weight=weight):
                self.assertEqual(capacity_status(74, weight), result)

    def test_outside_chart_blocks_any_load(self):
        self.assertEqual(capacity_status(151, 8_000), ("outside", None))

    def test_capacity_does_not_increase_as_radius_increases(self):
        capacities = [
            capacity_for_radius(radius)[1]
            for radius in range(151)
        ]
        self.assertTrue(all(capacity is not None for capacity in capacities))
        self.assertTrue(
            all(
                earlier >= later
                for earlier, later in zip(capacities, capacities[1:])
            )
        )


class PrecisionTests(unittest.TestCase):
    def test_precision_bonus_boundaries(self):
        expected = {
            0: 50,
            2: 50,
            2.01: 25,
            5: 25,
            5.01: 0,
            10: 0,
        }
        for distance, bonus in expected.items():
            with self.subTest(distance=distance):
                self.assertEqual(precision_bonus(distance), bonus)

    def test_delivery_zone_includes_ten_feet_but_not_ten_point_one(self):
        self.assertTrue(within_delivery_zone(10))
        self.assertFalse(within_delivery_zone(10.1))

    def test_delivery_points_match_the_three_load_example(self):
        points = [delivery_points(distance) for distance in (1, 4, 8)]
        self.assertEqual(points, [150, 125, 100])
        self.assertEqual(sum(points), 375)
        self.assertIsNone(delivery_points(10.1))


class WindTests(unittest.TestCase):
    def test_wind_displacement_is_strength_times_elapsed_time(self):
        self.assertEqual(wind_displacement(2, 5), 10)
        self.assertEqual(wind_displacement(0, 5), 0)


if __name__ == "__main__":
    unittest.main()
