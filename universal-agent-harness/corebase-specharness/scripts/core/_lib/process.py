"""Run optional provider commands with bounded output."""

import os
import shlex
import shutil
import signal
import selectors
import subprocess
import time

MAX_OUTPUT_BYTES = 64 * 1024


def run_command(root, name, command, dry_run=False, timeout_seconds=300):
    argv = [str(part) for part in command]
    if dry_run:
        return {"name": name, "passed": None, "executed": False,
                "output_tail": "[dry-run] would run: " + shlex.join(argv),
                "truncated": False, "error": None, "duration_ms": 0}
    if not argv or not shutil.which(argv[0]):
        return {"name": name, "passed": False, "executed": False, "output_tail": "",
                "truncated": False, "error": f"UNAVAILABLE: tool '{argv[0] if argv else ''}' not found",
                "duration_ms": 0}

    started = time.monotonic()
    process = subprocess.Popen(argv, cwd=str(root), stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, start_new_session=True)
    pipe = process.stdout
    fd = pipe.fileno()
    os.set_blocking(fd, False)
    tail = bytearray()
    output_size = 0
    timed_out = False
    pipe_open = True

    with selectors.DefaultSelector() as selector:
        selector.register(pipe, selectors.EVENT_READ)

        def drain_available(wait_seconds):
            nonlocal output_size, pipe_open
            for _key, _events in selector.select(wait_seconds):
                while True:
                    try:
                        chunk = os.read(fd, 8192)
                    except BlockingIOError:
                        break
                    except OSError:
                        selector.unregister(pipe)
                        pipe_open = False
                        break
                    if not chunk:
                        selector.unregister(pipe)
                        pipe_open = False
                        break
                    output_size += len(chunk)
                    tail.extend(chunk)
                    if len(tail) > MAX_OUTPUT_BYTES:
                        del tail[:len(tail) - MAX_OUTPUT_BYTES]

        deadline = started + timeout_seconds
        while process.poll() is None or pipe_open:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                timed_out = True
                break
            drain_available(min(remaining, 0.1))

        if timed_out:
            try:
                os.killpg(process.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
            try:
                process.wait(timeout=1)
            except subprocess.TimeoutExpired:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                try:
                    process.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    pass

            cleanup_deadline = time.monotonic() + 1
            while pipe_open and time.monotonic() < cleanup_deadline:
                drain_available(min(cleanup_deadline - time.monotonic(), 0.1))
            if pipe_open:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                selector.unregister(pipe)
                pipe_open = False

    pipe.close()
    if timed_out:
        try:
            process.wait(timeout=0)
        except subprocess.TimeoutExpired:
            pass
    output = tail.decode("utf-8", errors="replace")
    passed = process.returncode == 0 and not timed_out
    return {"name": name, "passed": passed, "executed": True,
            "output_tail": output[-2000:], "truncated": output_size > MAX_OUTPUT_BYTES,
            "error": "TIMEOUT: " + output[-2000:] if timed_out else (None if passed else output[-2000:]),
            "duration_ms": int((time.monotonic() - started) * 1000)}
