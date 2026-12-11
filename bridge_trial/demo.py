from pathlib import Path
from tempfile import TemporaryDirectory
from .assessment import WaveUnavailable
from .desk import inspect
from .fieldwork import during_compaction, stop_and_reopen
from .fixtures import TRIAL, collect, sources
from .samples import SAMPLE_COUNT
from .station import Station


def show(label, left, right, expected, stage, peak, strict):
    try:
        result = inspect(left, right)
    except WaveUnavailable:
        print(label + ' result=wave_unavailable', flush=True)
        if strict:
            raise
        return False
    equal = result.wave == expected
    print('%s stage=%d bytes_equal=%s peak=%d' % (label, result.stage, equal, result.peak), flush=True)
    if not equal or result.stage != stage or result.peak != peak:
        raise AssertionError(label)
    return True


def exercise(root, strict=False):
    old, new = sources()
    late = SAMPLE_COUNT - 1
    peer = collect(root / 'b', 1, (old, new))
    before, after = (p.packet() for p in peer)
    live = Station(root / 'live', TRIAL, 0)
    live.confirm(1, old)
    a, b = during_compaction(live, new)
    print('packets old_bytes=%d new_bytes=%d' % (len(a), len(b)), flush=True)
    show('paused.old', a, before, old, 1, late, True)
    show('paused.new', b, after, new, 2, 0, True)
    mixed = show('paused.mixed', a, after, old, 1, late, False)
    for window, stage in (('confirm-half', 1), ('confirm-durable', 2)):
        location = root / window
        reopened = stop_and_reopen(location, old, new, window)
        report = reopened.point().packet()
        common = before if stage == 1 else after
        source, peak = (old, late) if stage == 1 else (new, 0)
        show(window + '.reopen', report, common, source, stage, peak, True)
        if stage == 1:
            mixed = show(window + '.mixed', report, after, old, 1, late, False) and mixed
        reopened.confirm(2, new)
        reopened.compact()
        del reopened
        final = Station(location, TRIAL, 0).point().packet()
        show(window + '.resume', final, after, new, 2, 0, True)
    if strict and not mixed:
        raise AssertionError('mixed measurement unavailable')


if __name__ == '__main__':
    with TemporaryDirectory() as name:
        exercise(Path(name))
