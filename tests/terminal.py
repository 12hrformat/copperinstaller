"""Exercise the keyboard UI in a pseudo-terminal on Linux."""
import os
import pty
import select
import subprocess
import tempfile
import time
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    core = Path(temp) / "core"
    core.write_text(
        "#!/bin/sh\n"
        "case \"$1\" in\n"
        "packages) echo '  [ ] curl tools' ;;\n"
        "add-user) IFS= read -r a; IFS= read -r b; "
        "[ \"$2\" = alice ] && [ \"$a\" = \"$b\" ] && [ -n \"$a\" ] ;;\n"
        "*) exit 1 ;;\n"
        "esac\n"
    )
    core.chmod(0o755)
    fake_id = Path(temp) / "id"
    fake_id.write_text("#!/bin/sh\necho \"${FAKE_UID:-0}\"\n")
    fake_id.chmod(0o755)
    env = dict(os.environ, PATH=temp + os.pathsep + os.environ["PATH"],
               COPPERINSTALLER_CORE=str(core))
    denied = subprocess.run(
        ["/bin/sh", str(root / "src/copperinstaller")],
        env=dict(env, FAKE_UID="1000"), capture_output=True, text=True)
    assert denied.returncode != 0 and "root" in denied.stderr.lower()
    pid, fd = pty.fork()
    if pid == 0:
        os.environ.update(env)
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
        os.write(fd, b"\r")
        wait_for(b"Users")
        os.write(fd, b"\r")
        wait_for(b"Username: ")
        os.write(fd, b"alice\r")
        wait_for(b"Administrator access?")
        os.write(fd, b"\r")
        wait_for(b"Password: ")
        os.write(fd, b"example\r")
        wait_for(b"Repeat password: ")
        os.write(fd, b"example\r")
        wait_for(b"User staged.")
        os.write(fd, b"\r")
        wait_for(b"Users")
        os.write(fd, b"q")
        wait_for(b"Setup")
        os.write(fd, b"q")
        _, status = os.waitpid(pid, 0)
        assert os.waitstatus_to_exitcode(status) == 0
        while select.select([fd], [], [], 0)[0]:
            try:
                output.extend(os.read(fd, 65536))
            except OSError:
                break
        assert b"\x1b[2J\x1b[H" in output
        assert b"example" not in output
    finally:
        os.close(fd)
