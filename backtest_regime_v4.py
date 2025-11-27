
import pandas as pd
import numpy as np
import json
from pathlib import Path
from regime_classifier_v4 import RegimeClassifier

np.random.seed(20250202)

df = pd.read_csv("features_snapshot_v3.csv", parse_dates=["timestamp"])
df.set_index("timestamp", inplace=True)

def true_label(row):
    if row["vix_abs"] >= 22: return 1
    if row["corr_abs"] >= 0.70: return 1
    if row["vix_z"] >= 1.2: return 1
    if row["corr_z"] >= 1.5: return 1
    return 0

clf = RegimeClassifier("regime_thresholds_v3.json")
pred = clf.classify_series(df)

df["true_label"] = df.apply(true_label, axis=1)
df["pred_label"] = (pred["regime"] == "high_vol").astype(int)
df["reason"] = pred["reason"]

TP = int(((df.true_label == 1) & (df.pred_label == 1)).sum())
FP = int(((df.true_label == 0) & (df.pred_label == 1)).sum())
TN = int(((df.true_label == 0) & (df.pred_label == 0)).sum())
FN = int(((df.true_label == 1) & (df.pred_label == 0)).sum())

precision = TP / (TP + FP + 1e-6)
recall = TP / (TP + FN + 1e-6)
f1 = 2 * precision * recall / (precision + recall + 1e-6)
acc = (TP + TN) / (TP + TN + FP + FN + 1e-6)

ev = Path("sprint2_v4/evidence/sprint2/regime")
ev.mkdir(parents=True, exist_ok=True)

summary = {
    "accuracy": acc,
    "precision": precision,
    "recall": recall,
    "f1": f1,
    "confusion_matrix": {"TP": TP, "FP": FP, "TN": TN, "FN": FN}
}

(ev / "backtest_summary.json").write_text(json.dumps(summary, indent=2))
(ev / "current_sample.json").write_text(df.tail(20).to_json(orient="records", indent=2))

windows = {
    "GFC_2008": ["2008-08-01", "2009-06-01"],
    "COVID_2020": ["2020-02-01", "2020-06-01"]
}
(ev / "window_definitions.json").write_text(json.dumps(windows, indent=2))

print("Backtest complete. Evidence written.")
