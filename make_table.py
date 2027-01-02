import csv

from evaluate import judge, read

labels = read("data/labels.csv")
results = {**read("results_tune.csv"), **read("results_holdout.csv")}
with open("results/test_results.csv", "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(["photo", "set", "expected_response", "actual_response", "outcome", "observation"])
    for name, label in labels.items():
        if label["split"] == "exclude" or name not in results:
            continue
        response = results[name]["response"]
        writer.writerow([name, label["split"], label["expected_response"], response,
                         judge(response, label["accepted_colors"]), ""])
print("wrote results/test_results.csv")
