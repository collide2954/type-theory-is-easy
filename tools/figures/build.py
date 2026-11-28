"""Render every book figure into src/images.

Run from the repository root:  python tools/figures/build.py [name ...]
"""

import importlib
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

CHAPTERS = ["ch01", "ch02", "ch03", "ch04", "ch05", "ch06", "ch07", "ch08", "ch09", "ch10"]
OUT = HERE.parent.parent / "src" / "images"


def main(only):
    count = 0
    for chapter in CHAPTERS:
        try:
            module = importlib.import_module(chapter)
        except ModuleNotFoundError:
            continue
        for build in module.FIGURES:
            sketch = build()
            if only and sketch.name not in only:
                continue
            (OUT / f"{sketch.name}.svg").write_text(sketch.svg(), encoding="utf-8")
            for warning in sketch.warnings:
                print("warning:", warning)
            count += 1
    print(f"wrote {count} figures to {OUT}")


if __name__ == "__main__":
    main(set(sys.argv[1:]))
