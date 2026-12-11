import hashlib
import itertools
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from bridge_trial import assess
from bridge_trial.fixtures import collect
from bridge_trial.samples import WAVE_BYTES


class AllPairs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.waves = [hashlib.shake_256(seed).digest(WAVE_BYTES) for seed in (b'initial survey', b'repeat survey')]
        cls.peaks = []
        for wave in cls.waves:
            values = (abs(x) for x, in struct.iter_unpack('<h', wave))
            cls.peaks.append(max(enumerate(values), key=lambda entry: entry[1])[0])
        with TemporaryDirectory() as name:
            cls.packets = []
            for site in range(3):
                points = collect(Path(name) / str(site), site, cls.waves)
                cls.packets.append([point.packet() for point in points])

    def check_progress(self, pairs):
        for a, b in itertools.permutations(range(3), 2):
            for i, j in pairs:
                with self.subTest(sites=(a, b), stages=(i + 1, j + 1)):
                    left, right = self.packets[a][i], self.packets[b][j]
                    self.assertLessEqual(max(len(left), len(right)), 3 * 1024 * 1024 + 4096)
                    result = assess(left, right)
                    index = min(i, j)
                    self.assertEqual(result.stage, index + 1)
                    self.assertTrue(result.wave == self.waves[index], 'wave differs from acquisition')
                    self.assertEqual(result.peak, self.peaks[index])

    def test_equal_progress(self):
        self.check_progress(((0, 0), (1, 1)))

    def test_mixed_progress(self):
        self.check_progress(((0, 1), (1, 0)))
