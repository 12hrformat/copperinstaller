"""Exercise the keyboard UI in a pseudo-terminal on Linux."""
import os
import pty
import select
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    core = Path(temp) / "core"
    core.write_text("#!/bin/sh\n[ \"$1\" = packages ] && echo '  [ ] curl tools'\n")
    core.chmod(0o755)
    pid, fd = pty.fork()
    if pid == 0:
        os.environ["COPPERINSTALLER_CORE"] = str(core)
        os.execv("/bin/sh", ["sh", str(root / "src/copperinstaller")])
    output = bytearray()

    def wait_for(marker):
        deadline = time.monotonic() + 10
        start = len(output)
        while time.monotonic() < deadline:
            ready, _, _ = select.select([fd], [], [], 0.2)
            if ready:
                try:
                    output.extend(os.read(fd, 65536))
                except OSError:
                    break
                if marker in output[start:]:
                    return
        raise AssertionError(f"Missing {marker!r}: {output[-1000:]!r}")

    try:
        wait_for(b"Setup")
        os.write(fd, b"j")
        wait_for(b"> Keyboard layout")
        os.write(fd, b"j")
        wait_for(b"> Software packages")
        os.write(fd, b"\r")
        wait_for(b"Packages")
        os.write(fd, b"q")
        wait_for(b"Setup")
        os.write(fd, b"q")
        _, status = os.waitpid(pid, 0)
        assert os.waitstatus_to_exitcode(status) == 0
    finally:
        os.close(fd)
