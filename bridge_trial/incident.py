from pathlib import Path
from tempfile import TemporaryDirectory
from .assessment import WaveUnavailable
from .desk import inspect
from .fixtures import collect, sources
from .samples import SAMPLE_COUNT, WAVE_BYTES


def capture(root, old, new):
    left = collect(root / 'a', 0, (old,))[0].packet()
    right = collect(root / 'b', 1, (old, new))[1].packet()
    return left, right


def replay(root):
    old, new = sources()
    silent = bytes(WAVE_BYTES)
    pair = capture(root / 'impulse', old, new)
    other = capture(root / 'quiet', silent, new)
    print('packets old_bytes=%d new_bytes=%d' % tuple(map(len, pair)), flush=True)
    print('identical_shipments=%s' % (pair == other), flush=True)
    rejected = 0
    for packets, source, peak in ((pair, old, SAMPLE_COUNT - 1), (other, silent, 0)):
        try:
            result = inspect(*packets)
        except WaveUnavailable:
            rejected += 1
            continue
        if (result.stage, result.wave, result.peak) != (1, source, peak):
            raise AssertionError('wrong common measurement or impulse location')
        print('common=%d bytes=%d peak=%d' % (result.stage, len(result.wave), result.peak))
    if rejected == 2 and pair == other:
        print('MIXED_WAVE_UNAVAILABLE', flush=True)
        return 1
    if rejected:
        raise AssertionError('valid station pair rejected')
    return 0


if __name__ == '__main__':
    with TemporaryDirectory() as name:
        raise SystemExit(replay(Path(name)))
