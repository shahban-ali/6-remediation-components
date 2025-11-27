
import json
from datetime import datetime
from pathlib import Path

P1_PATH = Path("sprint2_v4/evidence/sprint2/regime/p1_alerts.jsonl")
P1_PATH.parent.mkdir(parents=True, exist_ok=True)

def write_p1_alert(missing_cols):
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "missing_columns": missing_cols,
        "fallback_regime": "normal"
    }
    with open(P1_PATH, "a") as f:
        f.write(json.dumps(entry) + "\n")
