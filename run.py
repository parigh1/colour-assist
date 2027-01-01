import argparse
import csv
import time
from pathlib import Path

from src import config
from src.colors import cluster
from src.correct import correct
from src.describe import describe
from src.load import load_image
from src.naming import name_colour, second_guess
from src.quality import check
from src.roi import get_pixels, is_patterned, load_model


def process(path):
    rgb = load_image(path)
    problem = check(rgb) if config.QUALITY_GATE else None
    if problem:
        return problem
    pixels = correct(get_pixels(rgb), rgb)
    patterned = config.PATTERN_CHECK and is_patterned(rgb)
    clusters = cluster(pixels)
    other = second_guess(clusters[0][0]) if config.HEDGE else None
    return describe([(name_colour(c), share) for c, share in clusters], patterned, other)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", default="results.csv")
    args = parser.parse_args()

    folder = Path(args.input)
    if not folder.is_dir():
        parser.error(f"not a folder: {folder}")

    files = sorted(p for p in folder.iterdir()
                   if p.is_file() and p.suffix.lower() in config.EXTENSIONS)

    start = time.perf_counter()
    if config.ROI_METHOD == "u2netp":
        load_model()
    print(f"Model load: {time.perf_counter() - start:.3f}s")

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["image", "response", "time_taken_seconds"])
        for path in files:
            start = time.perf_counter()
            try:
                response = process(path)
            except Exception as error:
                print(f"{path.name}: {error}")
                response = "Could not read this image. Please take it again."
            writer.writerow([path.name, response, f"{time.perf_counter() - start:.3f}"])

    print(f"{len(files)} images written to {output}")


if __name__ == "__main__":
    main()
