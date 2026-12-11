from .assessment import Assessment, InvalidPair, WaveUnavailable
from .packet import decode
from .samples import WAVE_BYTES
from .stripe import assemble


def assess(left, right):
    a, b = decode(left), decode(right)
    if a.trial != b.trial or a.site == b.site:
        raise InvalidPair('invalid station pair')
    if a.stage != b.stage:
        raise WaveUnavailable('incomplete waveform')
    if len(a.main) != WAVE_BYTES // 2 or len(b.main) != WAVE_BYTES // 2:
        raise WaveUnavailable('incomplete waveform')
    return Assessment.from_wave(a.stage, assemble({a.site: a.main, b.site: b.main}))
