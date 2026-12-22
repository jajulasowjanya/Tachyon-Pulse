import threading
import time
from thread_sampler import sample_threads


def busy(stop):
    while not stop.is_set():
        time.sleep(0.001)



