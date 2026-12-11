import os
from pathlib import Path


def sync_file(stream):
    stream.flush()
    os.fsync(stream.fileno())


def sync_dir(directory):
    fd = os.open(directory, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def publish(staged, target):
    os.replace(staged, target)
    sync_dir(Path(target).parent)
