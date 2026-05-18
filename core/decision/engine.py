from typing import List, Dict
from dataclasses import dataclass


# =========================================================
# ■ DATA MODEL
# =========================================================
@dataclass
class BusinessCandidate:
    id: str
    title: str
    description: str

    pain: float
    money: float
    urgency: float
    clarity: float

    competition: float
    execution_cost: float


@dataclass
class DecisionResult:
    selected_id: str
    why_now: str
    why_this: str
    risks: list

    expected_roi: float
    time_to_revenue_days: int
    confidence: float

    rejected: list


# =========================================================
# ■ DECISION ENGINE
# =========================================================
class DecisionEngine:

    def __init__(self):

        # =====================================================
        # ■ base weights
        # =====================================================
        self.weights = {
            "pain": 0.30,
            "money": 0.25,
            "urgency": 0.20,
            "clarity": 0.10,
            "competition": 0.10,
            "execution_cost": 0.05
        }

        self.min_logs_for_learning = 10
        self.learning_rate = 0.01
        self.stability = 0.85

        self._step_count = 0

        # =====================================================
        # ■ validation / debug
        # =====================================================
        self._last_validation = {}

        # =====================================================
        # ■ cluster injection（★ここが拡張ポイント）
        # =====================================================
        self.cluster_aware = None

    # =========================================================
    # ■ 外部からcluster接続
    # =========================================================
    def attach_cluster(self, cluster_engine):
        self.cluster_aware = cluster_engine

    # =========================================================
    # ■ SCORE
    # =========================================================
    def score(self, c: BusinessCandidate) -> float:

        base = (
            c.pain * self.weights["pain"] +
            c.money * self.weights["money"] +
            c.urgency * self.weights["urgency"] +
            c.clarity * self.weights["clarity"] +
            (1 - c.competition) * self.weights["competition"] +
            (1 - c.execution_cost) * self.weights["execution_cost"]
        )

        # =====================================================
        # ■ cluster補正（あれば適用）
        # =====================================================
        if self.cluster_aware:
            features = {
                "pain": c.pain,
                "money": c.money,
                "urgency": c.urgency,
                "clarity": c.clarity,
                "competition": c.competition,
                "execution_cost": c.execution_cost
            }

            try:
                base = self.cluster_aware.apply(features, base)
            except Exception:
                pass

        return base

    # =========================================================
    # ■ DECIDE
    # =========================================================
    def decide(self, candidates: List[BusinessCandidate]) -> DecisionResult:

        scored = [(c, self.score(c)) for c in candidates]
        scored.sort(key=lambda x: x[1], reverse=True)

        selected = scored[0][0]
        rejected = [c.id for c, _ in scored[1:]]

        expected_roi = selected.money * selected.pain * selected.urgency

        return DecisionResult(
            selected_id=selected.id,
            why_now=self._why_now(selected),
            why_this=self._why_this(selected),
            risks=self._risk_analysis(selected),
            expected_roi=round(expected_roi, 3),
            time_to_revenue_days=self._estimate_time(selected),
            confidence=round(scored[0][1], 3),
            rejected=rejected
        )

    # =========================================================
    # ■ EXPLANATION
    # =========================================================
    def _why_now(self, c):
        return "緊急性が高く即実装領域" if c.urgency > 0.7 else "市場はあるが競争前段階"

    def _why_this(self, c):
        return "ユーザーの痛みが強く支払い意欲が高い" if c.pain > 0.8 else "構造的にスケール可能"

    def _risk_analysis(self, c):
        risks = []
        if c.competition > 0.7:
            risks.append("競争が激しい")
        if c.execution_cost > 0.7:
            risks.append("実装コストが高い")
        if c.money < 0.4:
            risks.append("収益性が弱い")
        return risks

    def _estimate_time(self, c):
        base = 30
        if c.urgency > 0.7:
            base -= 10
        if c.execution_cost > 0.7:
            base += 20
        return max(5, base)

    # =========================================================
    # ■ LEARNING CORE
    # =========================================================
    def update_weights(self, learning_logs: list):

        if len(learning_logs) < self.min_logs_for_learning:
            return

        success_logs = [l for l in learning_logs if l.get("success") is True]
        fail_logs = [l for l in learning_logs if l.get("success") is False]

        if len(success_logs) < 3 or len(fail_logs) < 3:
            return

        def get_features(log):
            return log.get("features", {})

        def avg(key, logs):
            vals = []
            for l in logs:
                f = get_features(l)
                vals.append(float(f.get(key, 0.0)))
            return sum(vals) / len(vals) if vals else 0.0

        validation = {}

        for key in self.weights.keys():

            success_avg = avg(key, success_logs)
            fail_avg = avg(key, fail_logs)

            diff = success_avg - fail_avg
            diff = max(-0.2, min(0.2, diff))

            update = self.learning_rate * diff

            self.weights[key] = (
                self.stability * self.weights[key] +
                (1 - self.stability) * (self.weights[key] + update)
            )

            validation[key] = {
                "success_avg": success_avg,
                "fail_avg": fail_avg,
                "diff": diff,
                "weight": self.weights[key]
            }

        # =====================================================
        # ■ 正規化
        # =====================================================
        total = sum(abs(v) for v in self.weights.values())

        if total > 0:
            for k in self.weights:
                self.weights[k] /= total

        self._normalize_floor()
        self._step_count += 1

        self._last_validation = validation

    # =========================================================
    # ■ 崩壊防止
    # =========================================================
    def _normalize_floor(self):
        min_weight = 0.03

        for k in self.weights:
            if self.weights[k] < min_weight:
                self.weights[k] = min_weight

        total = sum(self.weights.values())
        for k in self.weights:
            self.weights[k] /= total

    # =========================================================
    # ■ DEBUG
    # =========================================================
    def debug_weights(self):
        return {
            "weights": dict(self.weights),
            "steps": self._step_count
        }

    # =========================================================
    # ■ 学習信号の可視化
    # =========================================================
    def debug_learning_signal(self):
        return self._last_validation