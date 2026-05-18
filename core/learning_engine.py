import json
import os
from datetime import datetime


class LearningEngine:

    def __init__(self, path="memory/learning.json"):
        self.path = path

        if not os.path.exists(path):
            with open(path, "w") as f:
                json.dump([], f)


    # =========================================================
    # ■ ログ保存（Decision + MVP + 結果）
    # =========================================================
    def log(self, decision, mvp, evaluation="unknown"):

        with open(self.path, "r") as f:
            data = json.load(f)

        record = {
            "time": datetime.now().isoformat(),

            "selected_id": getattr(decision, "selected_id", None),
            "confidence": getattr(decision, "confidence", None),
            "expected_roi": getattr(decision, "expected_roi", None),

            "mvp": mvp,
            "evaluation": evaluation
        }

        data.append(record)

        # 最新だけ残す（肥大化防止）
        data = data[-500:]

        with open(self.path, "w") as f:
            json.dump(data, f, indent=2)


    # =========================================================
    # ■ 学習分析（超簡易）
    # =========================================================
    def analyze(self):

        with open(self.path, "r") as f:
            data = json.load(f)

        if len(data) < 5:
            return {
                "status": "not_enough_data",
                "count": len(data)
            }

        # 平均confidence
        avg_conf = sum([d["confidence"] for d in data if d["confidence"]]) / len(data)

        # ROI傾向
        avg_roi = sum([d["expected_roi"] for d in data if d["expected_roi"]]) / len(data)

        return {
            "status": "ok",
            "samples": len(data),
            "avg_confidence": avg_conf,
            "avg_expected_roi": avg_roi
        }