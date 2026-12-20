import sys
import threading
import os


def format_frame(frame):
    code = frame.f_code
    return f"{code.co_name} ({os.path.basename(code.co_filename)}:{frame.f_lineno})"


def sample_threads(exclude_idents=(), max_depth=50):
    """Return one sample per thread. exclude_idents: thread ids to skip
    (the profiler passes its own sampling thread here)."""
    names = {t.ident: t.name for t in threading.enumerate()}
    samples = []
    for ident, frame in sys._current_frames().items():
        if ident in exclude_idents:
            continue
        stack = []
        while frame is not None and len(stack) < max_depth:
            stack.append(format_frame(frame))
            frame = frame.f_back
        stack.reverse()
        samples.append({
            "kind": "thread",
            "name": names.get(ident, f"thread-{ident}"),
            "state": "n/a",
            "stack": stack,
        })
    return samples
