"""Entry program for the make.fun bounty
FIRST NOTE: Badge Presentation Sprint.

The entry image is pre-rendered and stored in this repository as
entry.png (v15: a 1024x1024 render of zylvns.ai's SYMPHONY Detail
Passport document — FIRST NOTE badge #453, Prelude Pass #949,
melody E5 A5 E5 C4 C4 C4 C5 D5 — in the site's own navy-and-gold
document geometry, with the real badge medallion as the subject).
This program copies it, byte for byte, to the output path the
grader reads.

Standard library only. Deterministic: two runs write identical
bytes. No network access.
"""

import os
import shutil
from pathlib import Path


def main() -> int:
    repo_root = Path(__file__).resolve().parent
    source = repo_root / "entry.png"
    # The grader writes to /output; locally MAKEFUN_OUTPUT_DIR stands in for it.
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = out_dir / "entry.png"

    if not source.is_file():
        raise SystemExit(f"error: entry image missing: {source}")

    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)

    # The grader runs this twice; both runs must produce the same
    # bytes, so verify the copy matches the source exactly. The
    # source image itself is drawn by draw.py from the verified
    # facts; this entrypoint only moves it to the grader's path.
    if target.read_bytes() != source.read_bytes():
        raise SystemExit("error: output differs from entry image")

    print(f"wrote {target} ({target.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
