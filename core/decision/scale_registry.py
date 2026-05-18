import json
import os
from datetime import datetime


class ScaleRegistry:

    def __init__(self, path="memory/scaled_businesses.json"):
        self.path = path

        if not os.path.exists(self.path):
            with open(self.path, "w") as f:
                json.dump([], f)

    def add(self, mvp: dict, decision: object):

        with open(self.path, "r") as f:
            data = json.load(f)

        data.append({
            "timestamp": datetime.now().isoformat(),
            "mvp": mvp,
            "decision_id": decision.selected_id,
            "confidence": decision.confidence,
            "expected_roi": mvp.get("expected_roi", 0),
            "status": "candidate_to_scale"
        })

        with open(self.path, "w") as f:
            json.dump(data, f, indent=2)

    def list_all(self):
        with open(self.path, "r") as f:
            return json.load(f)