import struct
from pathlib import Path
from uuid import UUID
from .fsops import publish, sync_file


IDENTITY = struct.Struct('<4s16sB')


def open_directory(root, trial, site):
    if not isinstance(trial, UUID) or site not in (0, 1, 2):
        raise ValueError('invalid station identity')
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    target = root / 'identity'
    expected = IDENTITY.pack(b'BTS1', trial.bytes, site)
    if target.exists():
        if target.read_bytes() != expected:
            raise ValueError('directory belongs to another station or trial')
    else:
        staged = root / 'identity.new'
        with staged.open('wb') as stream:
            stream.write(expected)
            sync_file(stream)
        publish(staged, target)
    return root
