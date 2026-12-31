import argparse
import csv
import re
import statistics

WORDS = ["navy blue", "light blue", "dark blue", "dark green", "olive green", "black", "white",
         "grey", "red", "maroon", "pink", "orange", "brown", "beige", "cream", "yellow",
         "green", "blue", "purple"]
PATTERN = re.compile(r"\b(" + "|".join(WORDS) + r")\b")
RETAKE = ("could not read", "too dark", "try ", "move closer")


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
    total = correct = retake = 0
    times = []
    for name, label in labels.items():
        if label["split"] != args.split:
            continue
        if name not in results:
            print(f"MISSING {name}")
            continue
        response = results[name]["response"]
        times.append(float(results[name]["time_taken_seconds"]))
        total += 1
        if response.lower().startswith(RETAKE):
            retake += 1
            continue
        found = PATTERN.search(response.lower())
        if found and found.group(1) in label["accepted_colors"].split("|"):
            correct += 1
        else:
            print(f"WRONG {name}: got '{response}' expected '{label['expected_response']}'")

    if not total:
        print("No labelled images found.")
        return
    print(f"\nCorrect main colour: {correct}/{total}")
    print(f"Wrong: {total - correct - retake}/{total}")
    print(f"Retake requests: {retake}")
    print(f"Time median {statistics.median(times):.3f}s, worst {max(times):.3f}s")


if __name__ == "__main__":
    main()
