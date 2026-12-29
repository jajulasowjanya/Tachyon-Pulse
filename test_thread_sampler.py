import threading
import time
from thread_sampler import sample_threads


def busy(stop):
    while not stop.is_set():
        time.sleep(0.001)


def test_sees_named_thread_with_contract_shape():
    stop = threading.Event()
    t = threading.Thread(target=busy, args=(stop,), name="busy-thread")
    t.start()
    time.sleep(0.05)
    try:
        samples = sample_threads()
    finally:
        stop.set(); t.join()
    mine = [s for s in samples if s["name"] == "busy-thread"]
    assert mine and mine[0]["kind"] == "thread"
    assert any(f.startswith("busy ") for f in mine[0]["stack"])


def test_exclude_idents():
    me = threading.get_ident()
    assert all(s["name"] != "MainThread" for s in sample_threads({me}))
