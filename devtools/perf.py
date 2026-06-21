import time
from contextlib import contextmanager


@contextmanager
def timed(label, **fields):
    started = time.perf_counter()
    try:
        yield
    finally:
        elapsed_ms = (time.perf_counter() - started) * 1000
        extra = " ".join(f"{key}={value}" for key, value in fields.items())
        suffix = f" {extra}" if extra else ""
        print(f"[perf] label={label} ms={elapsed_ms:.1f}{suffix}")

