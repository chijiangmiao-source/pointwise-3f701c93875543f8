import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import UUID
from bridge_trial import InvalidPair, Station, assess
from bridge_trial.fixtures import TRIAL, collect, sources
from bridge_trial.samples import WAVE_BYTES


class OrdinaryShift(unittest.TestCase):
    def test_confirmation_and_reopen(self):
        with TemporaryDirectory() as name:
            old, new = sources()
            store = Station(name, TRIAL, 1)
            with self.assertRaises(LookupError):
                store.point()
            with self.assertRaises(ValueError):
                store.confirm(2, new)
            store.confirm(1, old)
            first = store.point().packet()
            self.assertEqual(store.confirm(1, old), 1)
            with self.assertRaises(ValueError):
                store.confirm(1, new)
            store.compact()
            store.confirm(2, new)
            current = store.point().packet()
            for _ in range(2):
                store = Station(name, TRIAL, 1)
                self.assertEqual(store.point().packet(), current)
                store.compact()
            self.assertNotEqual(first, current)
            with self.assertRaises(ValueError):
                Station(name, TRIAL, 2)

    def test_boundaries(self):
        raw = bytearray(WAVE_BYTES)
        struct.pack_into('<hh', raw, 42, -32767, 32767)
        quiet = bytes(WAVE_BYTES)
        with TemporaryDirectory() as name:
            root = Path(name)
            a = collect(root / 'a', 0, (quiet, raw))
            c = collect(root / 'c', 2, (quiet, raw))
            foreign = collect(root / 'x', 1, (quiet,), UUID(int=5))
            for index, peak in enumerate((0, 21)):
                result = assess(a[index].packet(), c[index].packet())
                self.assertEqual((result.wave, result.peak), ((quiet, bytes(raw))[index], peak))
            for other in (a[1], foreign[0]):
                with self.assertRaises(InvalidPair):
                    assess(a[0].packet(), other.packet())
