import struct


SAMPLE_COUNT = 2097152
WAVE_BYTES = 2 * SAMPLE_COUNT


def freeze(raw):
    wave = bytes(raw)
    if len(wave) != WAVE_BYTES:
        raise ValueError('wrong sample count')
    return wave


def peak_index(wave):
    best = -1
    peak = 0
    for index, (sample,) in enumerate(struct.iter_unpack('<h', wave)):
        magnitude = abs(sample)
        if magnitude > best:
            best = magnitude
            peak = index
    return peak
