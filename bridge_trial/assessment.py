from dataclasses import dataclass
from .samples import WAVE_BYTES, peak_index


class InvalidPair(ValueError):
    pass


class WaveUnavailable(LookupError):
    pass


@dataclass(frozen=True)
class Assessment:
    stage: int
    wave: bytes
    peak: int

    @classmethod
    def from_wave(cls, stage, wave):
        if len(wave) != WAVE_BYTES:
            raise WaveUnavailable('incomplete waveform')
        return cls(stage, wave, peak_index(wave))
