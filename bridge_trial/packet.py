import struct
from dataclasses import dataclass
from uuid import UUID


CAPACITY = 3 * 1024 * 1024 + 4096
HEADER = struct.Struct('<4s16sBBII')


@dataclass(frozen=True)
class Shipment:
    trial: UUID
    site: int
    stage: int
    main: bytes
    reserve: bytes


def encode(trial, site, stage, main, reserve):
    header = HEADER.pack(b'BWP1', trial.bytes, site, stage, len(main), len(reserve))
    packet = header + main + reserve
    if len(packet) > CAPACITY:
        raise BufferError('uplink capacity')
    return packet


def decode(packet):
    if not HEADER.size <= len(packet) <= CAPACITY:
        raise ValueError('bad shipment length')
    magic, trial, site, stage, size, extra = HEADER.unpack_from(packet)
    if magic != b'BWP1' or site > 2 or stage not in (1, 2):
        raise ValueError('bad shipment header')
    start = HEADER.size
    if start + size + extra != len(packet):
        raise ValueError('incomplete shipment')
    return Shipment(UUID(bytes=trial), site, stage, packet[start:start + size], packet[start + size:])
