from .samples import WAVE_BYTES


# A waveform is 4 MiB but one station's uplink is capped just below that, so
# no single shipment can carry a whole waveform.  Two independent stations
# must nevertheless reconstruct every byte of the measurement they both
# confirmed.  Coding is purely a function of the site number: a station seals
# its packet without knowing which partner the desk will pair it with.
#
# Initial-survey coding: split the wave into four 1 MiB blocks b0..b3 and use
# a (4, 3) erasure code over GF(2).  A stage-1 shipment carries three coded
# blocks in its 3 MiB main; a stage-2 shipment carries the single raw block
# b3 in its 1 MiB reserve.  Any two distinct sites' main blocks are mutually
# full rank, and any main plus any partner's reserve is full rank, so every
# valid pairing recovers all four original blocks.
BLOCK = 1024 * 1024
BLOCK_COUNT = WAVE_BYTES // BLOCK

# Repeat-survey coding: split the wave into two 2 MiB halves.  Every stage-2
# main is 2 MiB, so any two mains (4 MiB) rebuild the whole repeat wave.
HALF = WAVE_BYTES // 2

# GF(2) coefficient rows (one per carried block) for each site's main.
_MAIN_MATRIX = (
    ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0)),           # site 0: b0, b1, b2
    ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 1)),           # site 1: b0, b1, b2^b3
    ((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 1)),           # site 2: b0, b2, b1^b3
)


def xor_bytes(a, b):
    return (int.from_bytes(a, 'little') ^ int.from_bytes(b, 'little')).to_bytes(len(a), 'little')


def _blocks(wave):
    return [wave[index:index + BLOCK] for index in range(0, WAVE_BYTES, BLOCK)]


def _join(blocks):
    return b''.join(blocks)


def _encode(matrix_row, blocks):
    value = 0
    for coeff, block in zip(matrix_row, blocks):
        if coeff:
            value ^= int.from_bytes(block, 'little')
    return value.to_bytes(BLOCK, 'little')


def initial_main(wave, site):
    """3 MiB coded share of the initial wave for a stage-1 read point."""
    blocks = _blocks(wave)
    return _join(_encode(row, blocks) for row in _MAIN_MATRIX[site])


def initial_reserve(wave, site):
    """1 MiB complementary raw block (b3) for a stage-2 read point."""
    return _blocks(wave)[3]


def repeat_share(wave, site):
    """2 MiB share of the repeat wave for a stage-2 main."""
    front, back = wave[:HALF], wave[HALF:]
    if site == 0:
        return front
    if site == 1:
        return back
    return xor_bytes(front, back)


def _split_payload(payload):
    return [payload[offset:offset + BLOCK]
            for offset in range(0, len(payload), BLOCK)]


def _solve(equations):
    """Gaussian elimination over GF(2); equations are (coeff row, block bytes)."""
    rows = [(list(coeff), int.from_bytes(block, 'little'))
            for coeff, block in equations]
    pivots = {}
    for coeff, value in rows:
        while True:
            lead = next((index for index, bit in enumerate(coeff) if bit), None)
            if lead is None:
                break
            if lead in pivots:
                base_coeff, base_value = pivots[lead]
                coeff = [a ^ b for a, b in zip(coeff, base_coeff)]
                value ^= base_value
            else:
                pivots[lead] = (coeff, value)
                break
    if len(pivots) != BLOCK_COUNT:
        raise LookupError('initial wave blocks not recoverable')
    solved = [0] * BLOCK_COUNT
    for lead in range(BLOCK_COUNT - 1, -1, -1):
        coeff, value = pivots[lead]
        for index in range(lead + 1, BLOCK_COUNT):
            if coeff[index]:
                value ^= solved[index]
        solved[lead] = value
    return _join(value.to_bytes(BLOCK, 'little') for value in solved)


def assemble_initial(sites):
    """Rebuild the initial wave from two distinct sites' main shares."""
    equations = []
    for site, payload in sites.items():
        for row, block in zip(_MAIN_MATRIX[site], _split_payload(payload)):
            equations.append((row, block))
    return _solve(equations)


def assemble_repeat(sites):
    """Rebuild the repeat wave from two distinct sites' main shares."""
    if 0 in sites and 1 in sites:
        return sites[0] + sites[1]
    if 0 in sites:
        return sites[0] + xor_bytes(sites[0], sites[2])
    return xor_bytes(sites[1], sites[2]) + sites[1]


def assemble_mixed(initial_site, main, reserve_site, reserve):
    """Rebuild the initial wave from a stage-1 main and a stage-2 reserve."""
    equations = [(row, block) for row, block in
                 zip(_MAIN_MATRIX[initial_site], _split_payload(main))]
    equations.append(((0, 0, 0, 1), reserve))  # every reserve is raw b3
    return _solve(equations)
