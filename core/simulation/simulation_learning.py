from collections import defaultdict


class SimulationLearning:

    def __init__(self):

        # cluster別統計
        self.stats = defaultdict(lambda: {
            "passed": 0,
            "failed": 0,
            "avg_score_passed": 0,
            "avg_score_failed": 0
        })

    # =====================================================
    # ■ 学習（最重要）
    # =====================================================
    def update(self, cluster_id: int, sim_result: dict):

        passed = sim_result.get("passed", [])
        rejected = sim_result.get("rejected", [])

        s = self.stats[cluster_id]

        # 成功
        for p in passed:
            s["passed"] += 1
            s["avg_score_passed"] += p["score"]

        # 失敗
        for r in rejected:
            s["failed"] += 1
            s["avg_score_failed"] += r["score"]

    # =====================================================
    # ■ cluster傾向取得
    # =====================================================
    def get_signal(self, cluster_id: int):

        s = self.stats[cluster_id]

        total = s["passed"] + s["failed"]
        if total == 0:
            return {
                "pass_rate": 0.5,
                "confidence": 0.0
            }

        pass_rate = s["passed"] / total

        return {
            "pass_rate": pass_rate,
            "confidence": min(total / 50, 1.0)  # 学習量
        }