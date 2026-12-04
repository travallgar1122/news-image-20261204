"""Graded entrypoint (standard library only).

The poster is pre-rendered at build time by render.py. Here we just place
that file in the output directory, so every run writes identical bytes.
"""

import os
import shutil
from pathlib import Path


def main():
    source = Path(__file__).resolve().parent / "entry.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, out_dir / "entry.png")


if __name__ == "__main__":
    main()
