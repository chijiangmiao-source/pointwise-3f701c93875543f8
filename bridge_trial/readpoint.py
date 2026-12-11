from dataclasses import dataclass
from uuid import UUID
from .sender import dispatch


@dataclass(frozen=True)
class ReadPoint:
    trial: UUID
    site: int
    waves: tuple

    def packet(self):
        return dispatch(self.trial, self.site, self.waves)
