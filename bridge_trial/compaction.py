from . import journal, runfile
from .fsops import publish, sync_dir


def consolidate(root, waves, notify):
    if not waves:
        return
    staged = root / 'measurements.next'
    runfile.build(staged, waves, notify)
    publish(staged, root / 'measurements.run')
    for stage in range(1, len(waves) + 1):
        path = journal.slot(root, stage)
        if path.exists():
            path.unlink()
    sync_dir(root)
