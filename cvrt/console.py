from __future__ import annotations

import sys
import threading


PRINT_LOCK = threading.Lock()


def log(message: str, *, err: bool = False) -> None:
    stream = sys.stderr if err else sys.stdout
    with PRINT_LOCK:
        print(message, file=stream, flush=True)
