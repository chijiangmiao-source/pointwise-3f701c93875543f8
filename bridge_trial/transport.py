import struct


LENGTH = struct.Struct('<I')


def frame(payload):
    return LENGTH.pack(len(payload)) + payload


def take(stream):
    prefix = stream.read(LENGTH.size)
    if len(prefix) != LENGTH.size:
        raise EOFError('missing frame length')
    size, = LENGTH.unpack(prefix)
    payload = stream.read(size)
    if len(payload) != size:
        raise EOFError('short frame')
    return payload
