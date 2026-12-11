from . import journal, runfile


def recover(root):
    history = list(runfile.read(root / 'measurements.run'))
    for stage in (1, 2):
        wave = journal.confirmed(root, stage)
        if wave is None:
            continue
        if stage <= len(history):
            if history[stage - 1] != wave:
                raise OSError('run and journal disagree')
        elif stage == len(history) + 1:
            history.append(wave)
        else:
            raise OSError('nonconsecutive measurements')
    return tuple(history)
