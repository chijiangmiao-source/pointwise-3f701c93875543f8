from .packet import encode
from .stripe import initial_main, initial_reserve, repeat_share


def dispatch(trial, site, waves):
    stage = len(waves)
    if stage == 1:
        # Only the initial survey is confirmed.  The whole 3 MiB uplink (minus
        # header) is spent on three of its four 1 MiB blocks.
        main = initial_main(waves[0], site)
        return encode(trial, site, stage, main, b'')
    # Repeat confirmed: 2 MiB of repeat coding in main plus the single
    # complementary 1 MiB block of the initial survey in reserve.  A partner
    # that only confirmed the initial survey pairs this reserve against its
    # own 3 MiB main to recover every original byte of that survey.
    main = repeat_share(waves[1], site)
    reserve = initial_reserve(waves[0], site)
    return encode(trial, site, stage, main, reserve)
