import runpy
import sys
import threading
from collections import Counter

from thread_sampler import sample_threads
from async_tracker import find_loop, sample_tasks
from report import report


class Profiler:
    def __init__(self, interval=0.01):
        self.interval = interval
        self.counts = Counter()
        self.task_counts = Counter()
        self._stop = threading.Event()
        self._thread = None
        self._pending = None  # loop that hasn't answered yet

    def start(self):
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="profiler", daemon=True)
        self._thread.start()

    def stop(self):
        self._stop.set()
        self._thread.join()

    def _collect_tasks(self, loop):
        for s in sample_tasks(loop):
            self.task_counts[(s["name"], tuple(s["stack"]))] += 1
        self._pending = None

    def _run(self):
        me = threading.get_ident()
        while not self._stop.wait(self.interval):
            for s in sample_threads(exclude_idents={me}):
                key = (s["kind"], s["name"], s["state"], tuple(s["stack"]))
                self.counts[key] += 1
            loop = find_loop(sys._current_frames().values())
            if loop is not None and loop is not self._pending:
                self._pending = loop
                try:
                    loop.call_soon_threadsafe(self._collect_tasks, loop)
                except RuntimeError:  # loop just closed
                    pass


 if __name__ == "__main__":
    profiler = Profiler()
    profiler.start()
    try:
        runpy.run_path(sys.argv[1], run_name="__main__")
    finally:
        profiler.stop()
        report(profiler.counts)
        print("\nWaiting async tasks (samples):")
        for (name, stack), hits in profiler.task_counts.most_common(5):
            print(hits, name, " -> ".join(stack))
