"""Keep the local server on the current generator.

`python -m galactic.serve` runs `run`: the server is a child process, and this supervisor polls the model
inputs (`atlas.model_inputs`). Once they change and then hold still for SETTLE_S, a fresh interpreter must
import the package and build one system; only then is the child replaced. The new child's background
refresher rebuilds every stale system. An edit that does not build yet leaves the running server alone
until the files change again.
"""

from __future__ import annotations

import os
import socket
import subprocess
import sys
import threading
import time

from .atlas import MODEL_VERSION, model_inputs

POLL_S = 2.0
SETTLE_S = 10.0  # edits arrive as several saves in a row
CHECK_TIMEOUT_S = 300.0
STOP_TIMEOUT_S = 15.0
MAX_BACKOFF_S = 60.0
NO_WINDOW = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
CHECK = """\
from galactic.atlas import MODEL_VERSION, nearby_sectors
from galactic.galaxy import MILKY_WAY
from galactic.generate import generate_system_for
from galactic.stars import sun_position_pc
import galactic.serve
generate_system_for(next(r for _, stars in nearby_sectors(sun_position_pc(), 4, MILKY_WAY) for _, r in stars))
print(MODEL_VERSION)
"""


def signature() -> tuple:
    """Cheap change detector: size and modification time of every model input."""
    out = []
    for path in model_inputs():
        try:
            stat = path.stat()
        except FileNotFoundError:  # caught mid-save
            out.append(None)
        else:
            out.append((stat.st_mtime_ns, stat.st_size))
    return tuple(out)


def check() -> str | None:
    """The edited generator's version if it imports and builds a system in a fresh interpreter, else None."""
    try:
        done = subprocess.run([sys.executable, "-c", CHECK], capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=CHECK_TIMEOUT_S, creationflags=NO_WINDOW)
    except subprocess.TimeoutExpired:
        print("galactic: generator check timed out; keeping the running server", flush=True)
        return None
    if done.returncode:
        tail = "\n".join(done.stderr.strip().splitlines()[-5:])
        print(f"galactic: edited generator does not build yet; keeping the running server\n{tail}", flush=True)
        return None
    return done.stdout.split()[-1]


def _forward(stream) -> None:
    for line in stream:
        sys.stdout.buffer.write(line)
        sys.stdout.flush()


class Child:
    """The server process plus a control connection; closing it, or this process dying, stops the server.

    Not stdin: on Windows a thread blocked reading a stdin pipe also blocks the startup of every process
    that inherits that handle, which hangs the server's worker pool.
    """

    def __init__(self, argv: list[str]):
        self._listener = socket.create_server(("127.0.0.1", 0))
        self._control: socket.socket | None = None
        port = self._listener.getsockname()[1]
        self.process = subprocess.Popen(
            [sys.executable, "-m", "galactic.serve", "--serve-child", str(port), *argv],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, creationflags=NO_WINDOW)
        threading.Thread(target=self._accept, daemon=True).start()
        threading.Thread(target=_forward, args=(self.process.stdout,), daemon=True).start()

    def _accept(self) -> None:
        try:
            self._control, _ = self._listener.accept()
        except OSError:  # stopped before the server connected
            pass

    def poll(self) -> int | None:
        return self.process.poll()

    def stop(self) -> None:
        self._listener.close()
        if self._control is not None:
            self._control.close()
        try:
            self.process.wait(STOP_TIMEOUT_S)
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.process.wait()


def run(argv: list[str]) -> None:
    version, files, changed_at = MODEL_VERSION, signature(), None
    child, started, backoff = Child(argv), time.monotonic(), POLL_S
    try:
        while True:
            time.sleep(POLL_S)
            current = signature()
            if current != files:
                files, changed_at = current, time.monotonic()
            elif changed_at is not None and time.monotonic() - changed_at >= SETTLE_S:
                changed_at = None
                edited = check()
                if edited is not None and edited != version:
                    print(f"galactic: generator {version} -> {edited}; restarting the server", flush=True)
                    child.stop()
                    version, child, started = edited, Child(argv), time.monotonic()
            if (code := child.poll()) is not None:
                child.stop()
                backoff = POLL_S if time.monotonic() - started > MAX_BACKOFF_S else min(MAX_BACKOFF_S, 2 * backoff)
                print(f"galactic: server exited with code {code}; restarting in {backoff:.0f} s", flush=True)
                time.sleep(backoff)
                child, started = Child(argv), time.monotonic()
    except KeyboardInterrupt:
        pass
    finally:
        child.stop()
