import subprocess
import sys
from .assessment import Assessment, InvalidPair, WaveUnavailable
from .offline import RESULT
from .samples import WAVE_BYTES
from .transport import frame


def inspect(left, right):
    proc = subprocess.run([sys.executable, '-B', '-m', 'bridge_trial.offline'], input=frame(left) + frame(right), stdout=subprocess.PIPE, check=True)
    data = proc.stdout
    if data == b'I':
        raise InvalidPair('invalid station pair')
    if data == b'U':
        raise WaveUnavailable('incomplete waveform')
    if data[:1] != b'R' or len(data) != 1 + RESULT.size + WAVE_BYTES:
        raise OSError('incomplete desk response')
    stage, peak = RESULT.unpack_from(data, 1)
    return Assessment(stage, data[1 + RESULT.size:], peak)
