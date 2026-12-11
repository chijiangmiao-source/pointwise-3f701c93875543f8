import struct
from uuid import UUID
from .samples import SAMPLE_COUNT, WAVE_BYTES
from .station import Station


TRIAL = UUID(int=81)


def impulse(index, value):
    raw = bytearray(WAVE_BYTES)
    struct.pack_into('<h', raw, index * 2, value)
    return bytes(raw)


def sources():
    return impulse(SAMPLE_COUNT - 1, 9), impulse(0, -21)


def collect(root, site, waves, trial=TRIAL):
    station = Station(root, trial, site)
    points = []
    for stage, wave in enumerate(waves, 1):
        station.confirm(stage, wave)
        points.append(station.point())
    return points
