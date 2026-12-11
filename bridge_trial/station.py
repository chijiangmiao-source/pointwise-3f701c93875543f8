from threading import Lock
from . import acquisition, journal
from .compaction import consolidate
from .identity import open_directory
from .readpoint import ReadPoint
from .recovery import recover


def quiet(event):
    pass


class Station:
    def __init__(self, root, trial, site):
        self.root = open_directory(root, trial, site)
        self.trial = trial
        self.site = site
        self._history = recover(self.root)
        self._state = Lock()
        self._maintenance = Lock()

    def confirm(self, stage, raw, notify=quiet):
        with self._state:
            updated = acquisition.receive(self._history, stage, raw)
            if updated is not self._history:
                journal.append(self.root, stage, updated[-1], notify)
                self._history = updated
            return stage

    def point(self):
        with self._state:
            if not self._history:
                raise LookupError('station has no confirmed samples')
            return ReadPoint(self.trial, self.site, self._history)

    def compact(self, notify=quiet):
        with self._maintenance:
            with self._state:
                waves = self._history
            consolidate(self.root, waves, notify)
