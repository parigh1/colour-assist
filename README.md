# Colour Assist

An offline tool for blind users of a wearable camera. It takes a photo and returns a short sentence naming the colour, ready to be read aloud.

Examples: `Navy blue.` `Maroon or red.` `Too dark. Try brighter light.`

## Setup

Needs Python 3.11. Internet is needed only to install the packages.

    python -m venv .venv
    .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt

## Usage

    python run.py --input path/to/folder --output results.csv

Reads jpg, jpeg, png, webp and heic files. The CSV has three columns: `image`, `response`, `time_taken_seconds`.

## How it works

1. Load the photo, apply its rotation and resize it to 320 px.
2. Reject photos that are too dark, too bright or blurred.
3. Find the object with GrabCut.
4. Group its pixels into colours with k-means.
5. Name each colour with HSV rules.
6. Build the sentence, giving two names when unsure.

All settings are in `src/config.py`.

## Results

| Set | Photos | Correct or hedged | Retake requested | Wrong |
|---|---|---|---|---|
| Tuning | 40 | 31 | 2 | 7 |
| Holdout | 17 | 12 | 1 | 4 |

Scoring accepts several colour names per object, so some answers counted as correct are only partly right. The holdout set was run once, after the code was frozen. Details are in `results/test_results.csv` and `docs/EXPERIMENTS.md`.

## Limitations

- Brown, beige, coral and maroon are often confused.
- Warm or cool lighting shifts the result.
- Multi-coloured prints are described poorly.
- The dark and blur limits are based on very few photos.

## Project layout

    run.py            folder of photos to CSV
    evaluate.py       score a CSV against the labels
    experiments.py    compare optional stages
    make_table.py     build the test results table
    src/              pipeline stages and settings
    data/             tuning photos, holdout photos, labels
    models/           u2netp, used only for the object-detection comparison
    docs/             experiment log
    results/          test results

## Reproducing the evaluation

    python run.py --input data/tune --output results_tune.csv
    python run.py --input data/holdout --output results_holdout.csv
    python evaluate.py --results results_tune.csv --split tune
    python evaluate.py --results results_holdout.csv --split holdout
    python make_table.py
