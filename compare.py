import argparse
import csv
import statistics
import time
from pathlib import Path

from evaluate import PATTERN, read
from run import process
from src import config


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/tune")
    parser.add_argument("--labels", default="data/labels.csv")
    args = parser.parse_args()
    labels = {n: l for n, l in read(args.labels).items() if l["split"] == "tune"}

    for roi in ["centre", "grabcut", "u2netp"]:
        for naming in ["hsv", "anchors"]:
            config.ROI_METHOD, config.NAMING_METHOD = roi, naming
            correct, times, rows = 0, [], []
            for name, label in labels.items():
                start = time.perf_counter()
                response = process(Path(args.input) / name)
                times.append(time.perf_counter() - start)
                found = PATTERN.search(response.lower())
                correct += bool(found and found.group(1) in label["accepted_colors"].split("|"))
                rows.append([name, response])
            print(f"{roi:8} {naming:8} {correct}/{len(labels)}  "
                  f"median {statistics.median(times):.3f}s  worst {max(times):.3f}s")
            with open(f"results_{roi}_{naming}.csv", "w", newline="") as f:
                csv.writer(f).writerows([["image", "response"], *rows])


if __name__ == "__main__":
    main()
