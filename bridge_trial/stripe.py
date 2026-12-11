def xor_bytes(a, b):
    return (int.from_bytes(a, 'little') ^ int.from_bytes(b, 'little')).to_bytes(len(a), 'little')


def share(wave, site):
    mid = len(wave) // 2
    if site == 0:
        return wave[:mid]
    if site == 1:
        return wave[mid:]
    return xor_bytes(wave[:mid], wave[mid:])


def assemble(sites):
    if 0 in sites and 1 in sites:
        return sites[0] + sites[1]
    if 0 in sites:
        return sites[0] + xor_bytes(sites[0], sites[2])
    return xor_bytes(sites[1], sites[2]) + sites[1]
