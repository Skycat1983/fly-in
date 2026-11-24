"""Check benchmark exit statuses separately from the supplied-map targets."""

from contextlib import redirect_stdout
from io import StringIO
import unittest
from unittest.mock import patch

import benchmark


class BenchmarkTests(unittest.TestCase):
    """Distinguish invalid output, mandatory targets, and optional records."""

    def test_missed_required_target_fails(self) -> None:
        """A valid schedule still fails an unmet required target."""

        with patch.dict(benchmark.REQUIRED_TARGETS,
                        {"easy/01_linear_path.txt": 3}, clear=True), \
                patch.dict(benchmark.OPTIONAL_REFERENCES, {}, clear=True), \
                redirect_stdout(StringIO()) as output:
            self.assertEqual(benchmark.main(), 1)
        self.assertIn("over target", output.getvalue())

    def test_optional_reference_is_informational(self) -> None:
        """Exceeding only an optional reference does not fail the command."""

        with patch.dict(benchmark.REQUIRED_TARGETS, {}, clear=True), \
                patch.dict(benchmark.OPTIONAL_REFERENCES,
                           {"easy/01_linear_path.txt": 3}, clear=True), \
                redirect_stdout(StringIO()):
            self.assertEqual(benchmark.main(), 0)

    def test_invalid_schedule_fails_even_for_optional_map(self) -> None:
        """Optional optimization never exempts a schedule from validation."""

        with patch.dict(benchmark.REQUIRED_TARGETS, {}, clear=True), \
                patch.dict(benchmark.OPTIONAL_REFERENCES,
                           {"easy/01_linear_path.txt": 6}, clear=True), \
                patch("benchmark.FleetPlanner.choose_schedule",
                      return_value=[]), \
                redirect_stdout(StringIO()) as output:
            self.assertEqual(benchmark.main(), 1)
        self.assertIn("Not every drone", output.getvalue())
