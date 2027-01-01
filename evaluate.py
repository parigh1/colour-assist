import argparse
import csv
import re
import statistics
from collections import Counter

WORDS = ["navy blue", "light blue", "dark blue", "dark green", "olive green", "black", "white",
         "grey", "red", "maroon", "pink", "orange", "brown", "beige", "cream", "yellow",
         "green", "blue", "purple"]
PATTERN = re.compile(r"\b(" + "|".join(WORDS) + r")\b")
RETAKE = ("could not read", "too dark", "too bright", "too blurry")
BAD_PHOTO = {"too dark", "unusable", "low light", "blurry", "blocked"}


def judge(response, accepted):
    text = response.lower()
    accepted = set(accepted.split("|"))
    if text.startswith(RETAKE):
        return "retake justified" if accepted & BAD_PHOTO else "retake unnecessary"
    found = PATTERN.findall(text)
    if " or " in text:
        return "hedged correct" if accepted & set(found) else "hedged wrong"
    return "correct" if found and found[0] in accepted else "confident wrong"


def read(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {row["image"]: row for row in csv.DictReader(f)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default="results.csv")
    parser.add_argument("--labels", default="data/labels.csv")
    parser.add_argument("--split", default="tune")
    args = parser.parse_args()

    results, labels = read(args.results), read(args.labels)
    counts, times = Counter(), []
    for name, label in labels.items():
        if label["split"] != args.split:
            continue
        if name not in results:
            print(f"MISSING {name}")
            continue
        response = results[name]["response"]
        times.append(float(results[name]["time_taken_seconds"]))
        outcome = judge(response, label["accepted_colors"])
        counts[outcome] += 1
        if outcome in ("confident wrong", "hedged wrong", "retake unnecessary"):
            print(f"{outcome.upper()} {name}: got '{response}' expected '{label['expected_response']}'")

    if not times:
        print("No labelled images found.")
        return
    print()
    for outcome in ("correct", "hedged correct", "retake justified", "confident wrong",
                    "hedged wrong", "retake unnecessary"):
        print(f"{outcome}: {counts[outcome]}/{len(times)}")
    print(f"Time median {statistics.median(times):.3f}s, worst {max(times):.3f}s")


if __name__ == "__main__":
    main()
