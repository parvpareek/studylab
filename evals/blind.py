#!/usr/bin/env python3
"""Prepare two runs of one learner for a blind side-by-side judgment.

    python3 evals/blind.py <run> <run> <learner>            # random order
    python3 evals/blind.py <run> <run> <learner> --swap     # the opposite order of the last pair, to test the judge

Copies them to evals/runs/blind/<n>/X and /Y without the tutor's own notes or anything naming the run, and writes which
is which to evals/runs/blind-keys/<n>.json. The judge gets only the folder; open the key after it has answered.
"""
import json
import random
import shutil
import sys
from pathlib import Path

RUNS = Path(__file__).resolve().parent / "runs"
SECRET = shutil.ignore_patterns("friction.md", "summary.md", "judgment*.md", "sim-learner.json", "drafts", "tmp", "__pycache__")


def main() -> int:
    args = [a for a in sys.argv[1:] if a != "--swap"]
    if len(args) != 3:
        print(__doc__)
        return 2
    a, b, name = args
    keys = RUNS / "blind-keys"
    keys.mkdir(parents=True, exist_ok=True)
    old = [json.loads(p.read_text()) for p in sorted(keys.glob("*.json"), key=lambda p: int(p.stem))]
    order = random.sample([a, b], 2)
    if "--swap" in sys.argv:
        last = next((k for k in reversed(old) if k["learner"] == name and {k["X"], k["Y"]} == {a, b}), None)
        if last is None:
            print("nothing to swap: no earlier pair of these runs")
            return 2
        order = [last["Y"], last["X"]]
    n = str(len(old) + 1)
    for side, run in zip("XY", order):
        dest = RUNS / "blind" / n / side
        shutil.copytree(RUNS / run / name, dest, ignore=SECRET)
        for f in dest.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".json", ".ndjson", ""):
                text = f.read_text(encoding="utf-8")
                clean = text.replace(a, "this-run").replace(b, "this-run")
                if clean != text:
                    f.write_text(clean, encoding="utf-8")
    (keys / f"{n}.json").write_text(json.dumps({"learner": name, "X": order[0], "Y": order[1]}) + "\n")
    print(f"evals/runs/blind/{n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
