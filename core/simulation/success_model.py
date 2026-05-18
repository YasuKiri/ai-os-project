# core/simulation/success_model.py

from collections import defaultdict


class ClusterSuccessModel:

    def __init__(self):

        # =====================================================
        # ■ cluster別成功統計
        # =====================================================
        self.stats = {
            0: self._init_cluster(),
            1: self._init_cluster(),
            2: self._init_cluster()
        }

    def _init_cluster(self):
        return {
            "total": 0,
            "success": 0,

            "feature_sum": {
                "pain": 0.0,
                "money": 0.0,
                "urgency": 0.0,
                "clarity": 0.0,
                "competition": 0.0,
                "execution_cost": 0.0,
                "simulation_pass": 0.0
            },

            "threshold": 0.55
        }

    # =====================================================
    # ■ update（学習）
    # =====================================================
    def update(self, cluster_id: int, log: dict):

        s = self.stats[cluster_id]

        s["total"] += 1

        if log.get("success", False):
            s["success"] += 1

        features = log.get("features", {})

        for k in s["feature_sum"].keys():
            s["feature_sum"][k] += float(features.get(k, 0.0))

        # =====================================================
        # ■ threshold自動調整（重要）
        # =====================================================
        success_rate = s["success"] / max(s["total"], 1)

        if success_rate > 0.6:
            s["threshold"] = min(0.75, s["threshold"] + 0.01)

        elif success_rate < 0.3:
            s["threshold"] = max(0.4, s["threshold"] - 0.01)

    # =====================================================
    # ■ success pattern（平均特徴）
    # =====================================================
    def get_success_pattern(self, cluster_id: int):

        s = self.stats[cluster_id]

        if s["total"] == 0:
            return {}

        return {
            k: v / s["total"]
            for k, v in s["feature_sum"].items()
        }

    # =====================================================
    # ■ success rate
    # =====================================================
    def get_success_rate(self, cluster_id: int):

        s = self.stats[cluster_id]

        return s["success"] / max(s["total"], 1)

    # =====================================================
    # ■ threshold取得
    # =====================================================
    def get_threshold(self, cluster_id: int):

        return self.stats[cluster_id]["threshold"]

    # =====================================================
    # ■ debug
    # =====================================================
    def debug(self):

        return {
            cid: {
                "success_rate": self.get_success_rate(cid),
                "threshold": self.get_threshold(cid),
                "pattern": self.get_success_pattern(cid)
            }
            for cid in self.stats
        }