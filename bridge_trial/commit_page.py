import struct
import zlib
from .fsops import sync_file


PAGE = 4096
FIELDS = struct.Struct('<4sBII')


def seal(stage, wave):
    fields = FIELDS.pack(b'ACK1', stage, len(wave), zlib.crc32(wave))
    body = fields.ljust(PAGE - 4, b'\0')
    return body + struct.pack('<I', zlib.crc32(body))


def write_seal(stream, stage, wave, notify):
    page = seal(stage, wave)
    stream.write(page[:PAGE // 2])
    sync_file(stream)
    notify('confirm-half')
    stream.write(page[PAGE // 2:])
    sync_file(stream)
    notify('confirm-durable')


def checked(stage, wave, page):
    if len(page) != PAGE:
        return False
    if page != seal(stage, wave):
        raise OSError('damaged measurement confirmation')
    return True
