import multiprocessing
import signal
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from .fixtures import TRIAL
from .station import Station


def during_compaction(station, new_wave):
    reached = Event()
    release = Event()

    def pause(event):
        if event == 'compact-half':
            reached.set()
            if not release.wait(30):
                raise TimeoutError('compaction field gate')

    old_point = station.point()
    with ThreadPoolExecutor(max_workers=2) as workers:
        job = workers.submit(station.compact, pause)
        try:
            if not reached.wait(30):
                raise TimeoutError('no compacted page')
            confirmed = workers.submit(station.confirm, 2, new_wave).result(timeout=20)
            new_point = station.point()
            packets = old_point.packet(), new_point.packet()
            if confirmed != 2 or job.done():
                raise AssertionError('confirmation did not finish within pause')
        finally:
            release.set()
        job.result(timeout=30)
    return packets


def _writer(root, new_wave, window, channel):
    station = Station(root, TRIAL, 0)

    def pause(event):
        if event == window:
            channel.send(event)
            channel.recv()

    station.confirm(2, new_wave, pause)
    raise RuntimeError('requested stop window was not reached')


def stop_and_reopen(root, old_wave, new_wave, window):
    station = Station(root, TRIAL, 0)
    station.confirm(1, old_wave)
    station.compact()
    del station
    context = multiprocessing.get_context('spawn')
    host, device = context.Pipe()
    proc = context.Process(target=_writer, args=(root, new_wave, window, device))
    proc.start()
    device.close()
    try:
        if not host.poll(30) or host.recv() != window:
            raise RuntimeError('station did not reach requested I/O window')
        proc.kill()
        proc.join(15)
        if proc.exitcode != -signal.SIGKILL:
            raise RuntimeError('station termination not confirmed')
    finally:
        if proc.is_alive():
            proc.kill()
            proc.join()
        host.close()
        proc.close()
    return Station(root, TRIAL, 0)
