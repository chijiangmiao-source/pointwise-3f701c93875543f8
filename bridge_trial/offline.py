import struct
import sys
from .assessment import InvalidPair, WaveUnavailable
from .receiver import assess
from .transport import take


RESULT = struct.Struct('<BI')


def serve(source, sink):
    left, right = take(source), take(source)
    if source.read(1):
        raise ValueError('expected two shipments')
    try:
        result = assess(left, right)
    except InvalidPair:
        sink.write(b'I')
    except WaveUnavailable:
        sink.write(b'U')
    else:
        sink.write(b'R' + RESULT.pack(result.stage, result.peak))
        sink.write(result.wave)


if __name__ == '__main__':
    serve(sys.stdin.buffer, sys.stdout.buffer)
