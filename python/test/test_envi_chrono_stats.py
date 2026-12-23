from envi.chrono_stats import ChronoStats
from envi.chronometer import Chronometer
import envi.debug as debug

import contextlib
import io
import unittest
from unittest import mock


class TestChronoStats(unittest.TestCase):

    def test_chronometer(self) -> None:
        with mock.patch.object(Chronometer, "now", side_effect=[10.0, 12.5]):
            chronometer = Chronometer()
            self.assertIsNone(chronometer.duration)
            chronometer.stop()
        self.assertEqual(chronometer.duration, 2.5)
        with self.assertRaises(RuntimeError):
            chronometer.stop()

    def test_stats(self) -> None:
        stats = ChronoStats()
        self.assertEqual(stats.to_string(), "")
        with mock.patch.object(Chronometer, "now", side_effect=[0.0, 1.0, 1.0, 1.25]):
            stats.start("Scan")
            with self.assertRaises(RuntimeError):
                stats.start("Again")
            stats.finish(42)
            stats.start("Match patterns")
            with self.assertRaises(RuntimeError):
                stats.to_string()
            stats.finish()
        self.assertEqual(stats.to_string(), "Scan:           1.000000s (42)\nMatch patterns: 0.250000s")
        with self.assertRaises(RuntimeError):
            stats.finish()

    def test_debug_log(self) -> None:
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            debug.set_enabled(False)
            debug.log("hidden")
            debug.set_enabled(True)
            self.assertTrue(debug.is_enabled())
            debug.log("shown")
            debug.set_enabled(False)
        self.assertEqual(stderr.getvalue(), "\033[3mshown\033[0m\n")


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
