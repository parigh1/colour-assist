import argparse
import statistics
import time
from pathlib import Path

from evaluate import PATTERN, read
from run import process
from src import config

RUNS = {
    "baseline": {},
    "grayworld": {"CORRECTION": "grayworld"},
    "shades": {"CORRECTION": "shades"},
    "glare": {"FILTER_GLARE": True},
    "merge": {"MERGE_SHADES": True},
    "pattern": {"PATTERN_CHECK": True},
    "maroon100": {"MAROON_MAX_V": 100},
}
OFF = {"CORRECTION": "none", "FILTER_GLARE": False, "MERGE_SHADES": False,
       "PATTERN_CHECK": False, "MAROON_MAX_V": 140}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/tune")
    parser.add_argument("--labels", default="data/labels.csv")
    args = parser.parse_args()
    labels = {n: l for n, l in read(args.labels).items() if l["split"] == "tune"}
    base = None

    for run_name, changes in RUNS.items():
        for key, value in {**OFF, **changes}.items():
            setattr(config, key, value)
        right, times = set(), []
        for name, label in labels.items():
            start = time.perf_counter()
            found = PATTERN.search(process(Path(args.input) / name).lower())
            times.append(time.perf_counter() - start)
            if found and found.group(1) in label["accepted_colors"].split("|"):
                right.add(name)
        base = right if base is None else base
        print(f"{run_name:10} {len(right)}/{len(labels)}  gained {len(right - base)}  "
              f"lost {len(base - right)}  median {statistics.median(times):.3f}s")


if __name__ == "__main__":
    main()
