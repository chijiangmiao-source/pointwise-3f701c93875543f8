from .commit_page import PAGE, checked, write_seal
from .fsops import sync_dir
from .samples import WAVE_BYTES


def slot(root, stage):
    return root / ('measurement-%d.wal' % stage)


def append(root, stage, wave, notify):
    with slot(root, stage).open('wb') as stream:
        sync_dir(root)
        stream.write(wave)
        write_seal(stream, stage, wave, notify)


def confirmed(root, stage):
    path = slot(root, stage)
    if not path.exists():
        return None
    with path.open('rb') as stream:
        wave = stream.read(WAVE_BYTES)
        page = stream.read(PAGE)
        if not checked(stage, wave, page):
            return None
        if len(wave) != WAVE_BYTES or stream.read(1):
            raise OSError('invalid journal length')
        return wave
