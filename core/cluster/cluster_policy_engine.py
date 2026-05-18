from typing import List, Dict
from collections import defaultdict
import copy

from core.decision.engine import DecisionEngine


# =========================================================
# ■ CLUSTER POLICY ENGINE
# =========================================================
class ClusterPolicyEngine:

    def __init__(self, base_engine: DecisionEngine):
        self.base_engine = base_engine

        # clusterごとのエンジン
        self.engines: Dict[int, DecisionEngine] = {}

        # cluster特徴記録
        self.cluster_profiles = {}

    # =========================================================
    # ■ clusterごとにエンジン取得
    # =========================================================
    def get_engine(self, cluster_id: int) -> DecisionEngine:

        if cluster_id not in self.engines:
            engine = copy.deepcopy(self.base_engine)
            self.engines[cluster_id] = engine

        return self.engines[cluster_id]

    # =========================================================
    # ■ cluster profile更新
    # =========================================================
    def update_cluster_profiles(self, clusters_result: List[Dict]):

        """
        clusters_result:
        [
            {
                "cluster_id": 0,
                "features": {...},
                "success_rate": float,
                "avg_roi": float
            }
        ]
        """

        for c in clusters_result:

            cid = c["cluster_id"]

            self.cluster_profiles[cid] = {
                "features": c.get("features", {}),
                "success_rate": c.get("success_rate", 0),
                "avg_roi": c.get("avg_roi", 0)
            }

    # =========================================================
    # ■ clusterごとの戦略調整
    # =========================================================
    def adapt_policy(self):

        """
        clusterごとに重みを少し変える
        """

        for cid, profile in self.cluster_profiles.items():

            engine = self.get_engine(cid)

            f = profile["features"]
            success_rate = profile["success_rate"]

            # =================================================
            # ■ 戦略ロジック（重要）
            # =================================================

            # high pain cluster → pain重視
            if f.get("pain", 0) > 0.6:
                engine.weights["pain"] *= 1.1

            # high money cluster → money重視
            if f.get("money", 0) > 0.6:
                engine.weights["money"] *= 1.1

            # high competition → clarity重視
            if f.get("competition", 0) > 0.6:
                engine.weights["clarity"] *= 1.05

            # low success cluster → safety重視
            if success_rate < 0.4:
                engine.weights["execution_cost"] *= 1.2
                engine.weights["competition"] *= 1.1

            # fast ROI cluster
            if profile["avg_roi"] > 0.6:
                engine.weights["urgency"] *= 1.1

            # normalize
            self._normalize(engine)

    # =========================================================
    # ■ 正規化
    # =========================================================
    def _normalize(self, engine: DecisionEngine):

        total = sum(engine.weights.values())

        if total == 0:
            return

        for k in engine.weights:
            engine.weights[k] /= total

    # =========================================================
    # ■ cluster-aware decision
    # =========================================================
    def decide(self, cluster_id: int, candidates: List):

        engine = self.get_engine(cluster_id)

        return engine.decide(candidates)

    # =========================================================
    # ■ debug
    # =========================================================
    def debug(self):

        return {
            cid: {
                "weights": eng.weights,
                "profile": self.cluster_profiles.get(cid, {})
            }
            for cid, eng in self.engines.items()
        }