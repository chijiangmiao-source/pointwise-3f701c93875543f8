from .assessment import Assessment, InvalidPair, WaveUnavailable
from .packet import decode
from .samples import WAVE_BYTES
from .stripe import (
    BLOCK,
    assemble_initial,
    assemble_mixed,
    assemble_repeat,
)


MAIN_ONE = 3 * BLOCK          # stage-1 main: three 1 MiB initial blocks
MAIN_TWO = WAVE_BYTES // 2    # stage-2 main: 2 MiB repeat share
RESERVE_TWO = BLOCK           # stage-2 reserve: one 1 MiB initial block


def assess(left, right):
    a, b = decode(left), decode(right)
    if a.trial != b.trial or a.site == b.site:
        raise InvalidPair('invalid station pair')
    if a.stage == b.stage:
        if a.stage == 1:
            expected_main = (MAIN_ONE, 0)
            if not _shaped(a, *expected_main) or not _shaped(b, *expected_main):
                raise WaveUnavailable('incomplete waveform')
            wave = assemble_initial({a.site: a.main, b.site: b.main})
        else:
            expected_main = (MAIN_TWO, RESERVE_TWO)
            if not _shaped(a, *expected_main) or not _shaped(b, *expected_main):
                raise WaveUnavailable('incomplete waveform')
            wave = assemble_repeat({a.site: a.main, b.site: b.main})
        return Assessment.from_wave(a.stage, wave)
    # Mixed progress: the common, most recently shared measurement is the
    # initial survey.  The stage-2 partner contributes its reserve block.
    one, two = (a, b) if a.stage == 1 else (b, a)
    if not _shaped(one, MAIN_ONE, 0) or not _shaped(two, MAIN_TWO, RESERVE_TWO):
        raise WaveUnavailable('incomplete waveform')
    wave = assemble_mixed(one.site, one.main, two.site, two.reserve)
    return Assessment.from_wave(1, wave)


def _shaped(shipment, main_size, reserve_size):
    return len(shipment.main) == main_size and len(shipment.reserve) == reserve_size
