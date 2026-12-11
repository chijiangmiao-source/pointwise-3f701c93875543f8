from .packet import encode
from .stripe import share


def dispatch(trial, site, waves):
    stage = len(waves)
    main = share(waves[-1], site)
    reserve = b''
    if stage == 2:
        reserve = share(waves[0], site)[:1024 * 1024]
    return encode(trial, site, stage, main, reserve)
