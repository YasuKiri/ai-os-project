# core/simulation/simulation_threshold.py

class SimulationThreshold:

    def __init__(self):

        # =====================================================
        # ■ 初期threshold（cluster別）
        # =====================================================
        self.threshold = {
            0: 0.55,  # SaaS（安定）
            1: 0.50,  # バズ（緩い）
            2: 0.60   # 即金（厳選）
        }

        # =====================================================
        # ■ 学習係数
        # =====================================================
        self.lr = 0.02

    # =========================================================
    # ■ 現在threshold取得
    # =========================================================
    def get(self, cluster_id: int) -> float:
        return self.threshold.get(cluster_id, 0.55)

    # =========================================================
    # ■ simulation結果から更新
    # =========================================================
    def update(self, cluster_id: int, sim_result: dict):

        passed = len(sim_result.get("passed", []))
        rejected = len(sim_result.get("rejected", []))
        total = passed + rejected

        if total == 0:
            return

        pass_rate = passed / total

        current = self.threshold.get(cluster_id, 0.55)

        # =====================================================
        # ■ 理想レンジ（ここが重要）
        # =====================================================
        target_pass_rate = {
            0: 0.35,  # SaaS：厳しめ
            1: 0.55,  # バズ：中間
            2: 0.25   # 即金：かなり厳選
        }.get(cluster_id, 0.4)

        # =====================================================
        # ■ error
        # =====================================================
        error = pass_rate - target_pass_rate

        # =====================================================
        # ■ update rule
        # =====================================================
        new_threshold = current + (error * self.lr)

        # clamp
        new_threshold = max(0.2, min(0.85, new_threshold))

        self.threshold[cluster_id] = new_threshold

    # =========================================================
    # ■ debug
    # =========================================================
    def debug(self):
        return self.threshold