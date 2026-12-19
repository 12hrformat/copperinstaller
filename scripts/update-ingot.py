"""Update the Ingot package page from the verified build metadata."""
import json
import re
import sys
from pathlib import Path

page = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
if page["name"] != "copperinstaller" or page["category"] != "tools":
    raise SystemExit("Unexpected package")
if not re.fullmatch(r"[0-9a-f]{64}", page["sha256"]) or page["size"] <= 0:
    raise SystemExit("Invalid package digest or size")
if not page["url"].startswith("https://github.com/12hrformat/copper-ingot-repo/releases/download/"):
    raise SystemExit("Unexpected payload URL")
target = Path(sys.argv[2]) / "iso/copper/pkg/tools/copperinstaller"
if target.exists():
    old = json.loads(target.read_text(encoding="utf-8"))
    # A slower, older run must not overwrite a newer published build.
    pattern = r"^(\d+(?:\.\d+)*)-(\d+)$"
    previous = re.fullmatch(pattern, old.get("version", ""))
    current = re.fullmatch(pattern, page["version"])
    if previous and current:
        def order(match):
            return tuple(map(int, match[1].split("."))), int(match[2])
        if order(previous) >= order(current):
            print("An equal or newer package is already published.")
            raise SystemExit(0)
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(json.dumps(page, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
