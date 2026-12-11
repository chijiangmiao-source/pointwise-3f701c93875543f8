from .samples import freeze


def receive(history, stage, raw):
    if stage not in (1, 2):
        raise ValueError('unknown measurement')
    wave = freeze(raw)
    if stage <= len(history):
        if history[stage - 1] != wave:
            raise ValueError('different samples for confirmed measurement')
        return history
    if stage != len(history) + 1:
        raise ValueError('initial measurement missing')
    return history + (wave,)
