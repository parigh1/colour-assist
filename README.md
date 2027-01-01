# Colour Assist

Offline backend: a photo goes in, a short spoken-ready colour sentence comes out.

## Setup (Python 3.11, internet needed once)

    python -m venv .venv
    .venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
    pip install -r requirements.txt

## Run (works with the network off)

    python run.py --input path/to/folder --output results.csv

Accepts jpg, jpeg, png, webp and heic. Output columns: image, response, time_taken_seconds.

## Evaluate

    python run.py --input data/tune --output results_tune.csv
    python evaluate.py --results results_tune.csv --split tune
    python experiments.py

## How it works

load (rotation, resize to 320) -> quality check (dark, bright, blur) -> GrabCut object region
-> k-means colours -> HSV naming -> sentence, with "X or Y" when unsure.

Settings are in `src/config.py`.
