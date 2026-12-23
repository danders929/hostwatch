import unittest

from app.hostwatch import is_healthy, parse_meminfo


class HostwatchTests(unittest.TestCase):
    def test_memory_percent(self):
        text = "MemTotal: 1000 kB\nMemFree: 100 kB\nMemAvailable: 250 kB\n"
        self.assertEqual(parse_meminfo(text), 75.0)

    def test_healthy_below_limit(self):
        self.assertTrue(is_healthy(50, 90))

    def test_unhealthy_at_limit(self):
        self.assertFalse(is_healthy(90, 90))


if __name__ == "__main__":
    unittest.main()
