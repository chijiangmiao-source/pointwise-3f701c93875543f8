import struct
import zlib
from .commit_page import PAGE
from .fsops import sync_file
from .samples import WAVE_BYTES


HEADER = struct.Struct('<4sB')
CRC = struct.Struct('<I')


def build(staged, waves, notify):
    with staged.open('wb') as stream:
        stream.write(HEADER.pack(b'RUN1', len(waves)))
        for index, wave in enumerate(waves):
            block = memoryview(wave)
            if index == 0:
                stream.write(block[:PAGE // 2])
                sync_file(stream)
                notify('compact-half')
                block = block[PAGE // 2:]
            stream.write(block)
            stream.write(CRC.pack(zlib.crc32(wave)))
        sync_file(stream)


def read(path):
    if not path.exists():
        return ()
    with path.open('rb') as stream:
        magic, count = HEADER.unpack(stream.read(HEADER.size))
        if magic != b'RUN1' or count not in (1, 2):
            raise OSError('invalid run header')
        waves = []
        for _ in range(count):
            wave = stream.read(WAVE_BYTES)
            if len(wave) != WAVE_BYTES or stream.read(CRC.size) != CRC.pack(zlib.crc32(wave)):
                raise OSError('damaged run')
            waves.append(wave)
        if stream.read(1):
            raise OSError('trailing run bytes')
        return tuple(waves)
