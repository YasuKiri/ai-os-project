# core/simulation/market_scoring.py

from typing import Dict, List
import math


class MarketScoring:

    def __init__(self):

        # =====================================================
        # ■ cluster別の学習履歴
        # =====================================================
        self.history = {}

        # =====================================================
        # ■ cluster別の重み（Phase10追加）
        # =====================================================
        self.cluster_weights = {}

    # =========================================================
    # ■ cluster weight取得
    # =========================================================
    def _get_weights(self, cluster_id: int):

        return self.cluster_weights.get(cluster_id, {
            "pain": 1.0,
            "money": 1.0,
            "urgency": 1.0,
            "clarity": 1.0,
            "competition": 1.0,
            "execution_cost": 1.0,
        })

    # =====================================================
    # ■ candidate normalize
    # =====================================================
    def _normalize_item(self, item):

        # BusinessCandidate対応
        if hasattr(item, "__dict__"):
            return vars(item)

        return item

    # =====================================================
    # ■ メインスコアリング
    # =====================================================
    def score(self, cluster_id: int, item: Dict):

        item = self._normalize_item(item)
        w = self._get_weights(cluster_id)

        pain = float(item.get("pain", 0.5))
        money = float(item.get("money", 0.5))
        urgency = float(item.get("urgency", 0.5))
        clarity = float(item.get("clarity", 0.5))
        competition = float(item.get("competition", 0.5))
        execution_cost = float(item.get("execution_cost", 0.5))

        # =================================================
        # ■ base score（weighted）
        # =================================================
        score = 0.0
        score += pain * 0.25 * w["pain"]
        score += money * 0.25 * w["money"]
        score += urgency * 0.20 * w["urgency"]
        score += clarity * 0.15 * w["clarity"]
        score -= competition * 0.20 * w["competition"]
        score -= execution_cost * 0.20 * w["execution_cost"]

        return round(score, 4)

    # =====================================================
    # ■ simulation分析（Phase10強化版）
    # =====================================================
    def analyze(self, cluster_id: int, sim: Dict):

        passed = sim.get("passed", [])
        rejected = sim.get("rejected", [])

        total = len(passed) + len(rejected)
        if total == 0:
            return self._empty(cluster_id)

        # success rate
        success_rate = len(passed) / total

        # expected value
        avg_score = 0.0
        if passed:
            avg_score = sum(p["score"] for p in passed) / len(passed)

        expected_value = success_rate * avg_score

        # risk
        all_scores = []

        for x in passed:
            if isinstance(x, dict) and "score" in x:
                all_scores.append(x["score"])

        for x in rejected:
            if isinstance(x, dict) and "score" in x:
                all_scores.append(x["score"])

        if len(all_scores) > 1:
            mean = sum(all_scores) / len(all_scores)
            variance = sum((x - mean) ** 2 for x in all_scores) / len(all_scores)
            volatility = math.sqrt(variance)
        else:
            volatility = 0.0

        risk = (1 - success_rate) * 0.6 + volatility * 0.4
        confidence = success_rate * (1 - volatility)
        roi_score = expected_value * (1 - risk)

        # smoothing
        prev = self.history.get(cluster_id)

        if prev:
            expected_value = prev["expected_value"] * 0.7 + expected_value * 0.3
            success_rate = prev["success_rate"] * 0.7 + success_rate * 0.3
            risk = prev["risk"] * 0.7 + risk * 0.3
            confidence = prev["confidence"] * 0.7 + confidence * 0.3
            roi_score = prev["roi_score"] * 0.7 + roi_score * 0.3

        result = {
            "cluster_id": cluster_id,
            "expected_value": round(expected_value, 4),
            "success_rate": round(success_rate, 4),
            "risk": round(risk, 4),
            "volatility": round(volatility, 4),
            "confidence": round(confidence, 4),
            "roi_score": round(roi_score, 4),
        }

        self.history[cluster_id] = result

        return result

    # =====================================================
    # ■ portfolio ranking用（Phase10重要）
    # =====================================================
    def rank(self, cluster_id: int, candidates: List, sim: Dict):

        analysis = self.analyze(cluster_id, sim)

        ranked = []

        for c in candidates:

            normalized = self._normalize_item(c)
            s = self.score(cluster_id, normalized)

            final_score = (
                s * 0.5 +
                analysis["roi_score"] * 0.3 +
                analysis["confidence"] * 0.2
            )

            ranked.append({
                "item": normalized,
                "score": round(final_score, 4)
            })

        return sorted(ranked, key=lambda x: x["score"], reverse=True)

    # =====================================================
    # ■ empty fallback
    # =====================================================
    def _empty(self, cluster_id):
        return {
            "cluster_id": cluster_id,
            "expected_value": 0.0,
            "success_rate": 0.0,
            "risk": 1.0,
            "volatility": 1.0,
            "confidence": 0.0,
            "roi_score": 0.0,
        }