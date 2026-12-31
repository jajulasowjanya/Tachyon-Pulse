import asyncio

from thread_sampler import format_frame

def find_loop(frames):
    for frame in frames:
        while frame is not None:
            obj = frame.f_locals.get("self")
            if isinstance(obj, asyncio.AbstractEventLoop) and obj.is_running():
                return obj
            frame = frame.f_back

def sample_tasks(loop):
    samples = []
    for task in asyncio.all_tasks(loop):
        coro, stack = task.get_coro(), []
        while getattr(coro, "cr_frame", None) is not None:
            stack.append(format_frame(coro.cr_frame))
            coro = coro.cr_await
        if stack:
            samples.append({"kind": "task", "name": task.get_name(),
                            "state": "waiting", "stack": stack})
    return samples