
import numpy as np
import pandas as pd
import logging
from p1_logger_v4 import write_p1_alert

class RegimeClassifier:
    def __init__(self, thresholds_json):
        import json
        with open(thresholds_json) as f:
            self.th = json.load(f)

        h = self.th["hysteresis"]
        self.prob_enter = h["prob_enter"]
        self.prob_exit  = h["prob_exit"]
        self.confirm_ticks = h["confirm_ticks"]

        self.current_regime = "normal"
        self.enter_streak = 0
        self.exit_streak = 0

    def classify_row(self, row):
        required = ["vix_abs", "corr_abs", "vix_z", "corr_z"]

        # fallback
        if any(col not in row or pd.isna(row[col]) for col in required):
            missing_cols = [c for c in required if c not in row]
            write_p1_alert(missing_cols)
            logging.critical("P1 ALERT: missing columns → fallback to NORMAL")
            return {"regime": "normal", "prob": 0.0, "reason": "fallback"}

        # ABSOLUTE thresholds
        if row["vix_abs"] >= 22:
            return {"regime": "high_vol", "prob": 1.0, "reason": "abs_vix"}
        if row["corr_abs"] >= 0.70:
            return {"regime": "high_vol", "prob": 1.0, "reason": "abs_corr"}

        # Z thresholds
        if row["vix_z"] >= 1.2:
            return {"regime": "high_vol", "prob": 1.0, "reason": "z_vix"}
        if row["corr_z"] >= 1.5:
            return {"regime": "high_vol", "prob": 1.0, "reason": "z_corr"}

        # Probability model
        z_max = max(row["vix_z"], row["corr_z"])
        prob = 1 / (1 + np.exp(-z_max))
        prob = float(np.clip(prob, 0.01, 0.99))

        # hysteresis
        if self.current_regime == "normal":
            if prob >= self.prob_enter:
                self.enter_streak += 1
                if self.enter_streak >= self.confirm_ticks:
                    self.current_regime = "high_vol"
        else:
            if prob <= self.prob_exit:
                self.exit_streak += 1
                if self.exit_streak >= self.confirm_ticks:
                    self.current_regime = "normal"

        return {
            "regime": self.current_regime,
            "prob": prob,
            "reason": "prob_model"
        }

    def classify_series(self, df):
        rows = []
        for idx, row in df.iterrows():
            out = self.classify_row(row)
            out["timestamp"] = idx
            rows.append(out)
        return pd.DataFrame(rows).set_index("timestamp")
