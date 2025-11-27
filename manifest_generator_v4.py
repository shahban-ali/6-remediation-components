
import json
from pathlib import Path
from datetime import datetime
from hashing_utils_v4 import sha256_of_file

manifest_path = Path("sprint2_v4/evidence/sprint2/manifest.json")
manifest_path.parent.mkdir(parents=True, exist_ok=True)

manifest = {
    "timestamp": datetime.utcnow().isoformat(),
    "seed": 20250202,
    "files": {
        "features_snapshot": "features_snapshot_v3.csv",
        "thresholds": "regime_thresholds_v3.json"
    },
    "hashes": {
        "features_snapshot": sha256_of_file("features_snapshot_v3.csv"),
        "thresholds": sha256_of_file("regime_thresholds_v3.json")
    }
}

manifest_path.write_text(json.dumps(manifest, indent=2))
print("Manifest written →", manifest_path)
