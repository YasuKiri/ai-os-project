from dataclasses import dataclass
from typing import Dict, List
import copy

from core.decision.engine import DecisionEngine, BusinessCandidate


# =========================================================
# ■ CLUSTER STRATEGY DEFINITION
# =========================================================
@dataclass
class ClusterStrategy:
    name: str
    roi_weight: float
    risk_tolerance: float
    speed_bias: float
    execution_bias: float


# =========================================================
# ■ STRATEGY MAP
# =========================================================
CLUSTER_STRATEGIES = {
    0: ClusterStrategy(
        name="HIGH_ROI",
        roi_weight=1.5,
        risk_tolerance=0.7,
        speed_bias=0.8,
        execution_bias=0.6
    ),
    1: ClusterStrategy(
        name="SAFE_MODE",
        roi_weight=0.8,
        risk_tolerance=0.3,
        speed_bias=0.5,
        execution_bias=0.4
    ),
    2: ClusterStrategy(
        name="FAST_MVP",
        roi_weight=1.0,
        risk_tolerance=0.6,
        speed_bias=1.5,
        execution_bias=1.2
    ),
}


# =========================================================
# ■ CLUSTER DECISION ENGINE WRAPPER
# =========================================================
class ClusterDecisionEngine:

    def __init__(self, base_engine: DecisionEngine):
        self.base = base_engine
        self.engines: Dict[int, DecisionEngine] = {}
        self.strategies = CLUSTER_STRATEGIES

    # =====================================================
    # ■ ENGINE GETTER（クローン戦略）
    # =====================================================
    def get_engine(self, cluster_id: int) -> DecisionEngine:

        if cluster_id not in self.engines:
            cloned = copy.deepcopy(self.base)
            self.engines[cluster_id] = cloned

        return self.engines[cluster_id]


    # =====================================================
    # ■ SCORE OVERRIDE（戦略補正）
    # =====================================================
    def score_with_strategy(self, cluster_id: int, candidates: List[BusinessCandidate]):

        engine = self.get_engine(cluster_id)
        strategy = self.strategies.get(cluster_id, self.strategies[1])

        scored = []

        for c in candidates:

            base_score = engine.score(c)

            # ================================
            # ■ 戦略補正（ここが核）
            # ================================
            adjusted = (
                base_score
                * strategy.roi_weight * c.money
                * strategy.speed_bias * c.urgency
                * (1.0 - c.competition * (1.0 - strategy.risk_tolerance))
                * strategy.execution_bias * (1.0 - c.execution_cost)
            )

            scored.append((c, adjusted))

        scored.sort(key=lambda x: x[1], reverse=True)

        selected = scored[0][0]
        rejected = [c.id for c, _ in scored[1:]]

        return {
            "selected": selected,
            "rejected": rejected,
            "strategy": strategy.name,
            "score": scored[0][1]
        }


    # =====================================================
    # ■ UPDATE PER CLUSTER
    # =====================================================
    def update_cluster(self, cluster_id: int, logs: list):

        engine = self.get_engine(cluster_id)
        engine.update_weights(logs)

    # =====================================================
    # ■ DEBUG
    # =====================================================
    def debug(self):
        return {
            cid: {
                "strategy": self.strategies.get(cid).name if cid in self.strategies else "DEFAULT",
                "weights": eng.debug_weights()
            }
            for cid, eng in self.engines.items()
        }