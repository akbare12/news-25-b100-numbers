#!/usr/bin/env python3
"""Entry point for the news-image-20261125 bounty (b100, NUMBERS).

Stdlib only (os, shutil): copies the pre-rendered entry.png (rendered at
build time by gen.py, which uses Pillow) into the grader's output dir.
The grader runs this file with a read-only repo and an empty output dir.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise SystemExit("entry.png missing next to main.py")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    print("wrote %s" % dst)


if __name__ == "__main__":
    main()
