import sys
import threading
import os


def format_frame(frame):
    code = frame.f_code
    return f"{code.co_name} ({os.path.basename(code.co_filename)}:{frame.f_lineno})"



