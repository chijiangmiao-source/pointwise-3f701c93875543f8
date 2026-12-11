import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from bridge_trial.demo import exercise
from bridge_trial.incident import replay


class FieldShift(unittest.TestCase):
    def test_reported_incident(self):
        with TemporaryDirectory() as name:
            self.assertEqual(replay(Path(name)), 0)

    def test_live_and_reopened_shipments(self):
        with TemporaryDirectory() as name:
            exercise(Path(name), strict=True)
