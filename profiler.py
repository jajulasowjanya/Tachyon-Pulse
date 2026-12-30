from report import report
import runpy
import sys
import threading
from collections import Counter

from thread_sampler import sample_threads


class Profiler:
    def __init__(self, interval=0.01):
        self.interval = interval
        self.counts = Counter()  # (kind, name, state, stack) -> hits
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="profiler", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join()

    def _run(self):
        me = threading.get_ident()
        while not self._stop.wait(self.interval):
            for s in sample_threads(exclude_idents={me}):
                key = (s["kind"], s["name"], s["state"], tuple(s["stack"]))
                self.counts[key] += 1


if __name__ == "__main__":
    profiler = Profiler()
    profiler.start()
    try:
        runpy.run_path(sys.argv[1], run_name="__main__")
    finally:
        profiler.stop()
        report(profiler.counts)