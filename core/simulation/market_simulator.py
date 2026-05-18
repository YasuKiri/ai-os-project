from typing import List, Dict


class MarketSimulator:

    def __init__(self):

        # =====================================================
        # ■ cluster別の生存条件（ゲームルール）
        # =====================================================
        self.rules = {
            0: {  # SaaS（安定）
                "min_clarity": 0.6,
                "max_competition": 0.7,
                "min_money": 0.5,
                "min_pain": 0.5
            },
            1: {  # バズ（拡張）
                "min_urgency": 0.6,
                "min_pain": 0.5,
                "max_execution_cost": 0.8
            },
            2: {  # 即金（スピード）
                "min_urgency": 0.7,
                "max_execution_cost": 0.5,
                "min_money": 0.6
            }
        }

    # =====================================================
    # ■ score計算（確率モデル）
    # =====================================================
    def score(self, cluster_id: int, item: Dict) -> float:

        pain = float(item.get("pain", 0.5))
        money = float(item.get("money", 0.5))
        urgency = float(item.get("urgency", 0.5))
        clarity = float(item.get("clarity", 0.5))
        competition = float(item.get("competition", 0.5))
        execution_cost = float(item.get("execution_cost", 0.5))

        score = 0.0

        # =================================================
        # ■ base scoring model
        # =================================================
        score += pain * 0.25
        score += money * 0.25
        score += urgency * 0.2
        score += clarity * 0.15
        score -= competition * 0.15
        score -= execution_cost * 0.2

        # =================================================
        # ■ cluster bias
        # =================================================
        if cluster_id == 0:
            score += clarity * 0.2
            score -= competition * 0.3

        elif cluster_id == 1:
            score += urgency * 0.3
            score += pain * 0.2

        elif cluster_id == 2:
            score += money * 0.3
            score -= execution_cost * 0.3

        return round(score, 4)

    # =====================================================
    # ■ simulation gate（decision前フィルタ）
    # =====================================================
    def simulate(self, cluster_id: int, items: List[Dict]):

        rules = self.rules.get(cluster_id, {})

        passed = []
        rejected = []

        for item in items:

            score = self.score(cluster_id, item)

            fail_reason = []

            # =================================================
            # ■ hard filter（生存条件）
            # =================================================
            if "min_pain" in rules and item.get("pain", 0) < rules["min_pain"]:
                fail_reason.append("min_pain")
            if "min_money" in rules and item.get("money", 0) < rules["min_money"]:
                fail_reason.append("min_money")
            if "min_urgency" in rules and item.get("urgency", 0) < rules["min_urgency"]:
                fail_reason.append("min_urgency")
            if "min_clarity" in rules and item.get("clarity", 0) < rules["min_clarity"]:
                fail_reason.append("min_clarity")
            if "max_competition" in rules and item.get("competition", 0) > rules["max_competition"]:
                fail_reason.append("max_competition")
            if "max_execution_cost" in rules and item.get("execution_cost", 0) > rules["max_execution_cost"]:
                fail_reason.append("max_execution_cost")

            # =================================================
            # ■ hard reject
            # =================================================
            if fail_reason:
                rejected.append({
                    "item": item,
                    "score": score,
                    "reason": fail_reason
                })
                continue

            # =================================================
            # ■ soft threshold
            # =================================================
            passed_gate = score >= 0.55

            if passed_gate:
                passed.append({
                    "item": item,
                    "score": score
                })
            else:
                rejected.append({
                    "item": item,
                    "score": score,
                    "reason": ["low_score"]
                })

        # =====================================================
        # ■ sort
        # =====================================================
        passed = sorted(passed, key=lambda x: x["score"], reverse=True)

        return {
            "passed": passed[:5],
            "rejected": rejected,
            "pass_rate": len(passed) / max(len(items), 1),
            "cluster_id": cluster_id
        }

    # =====================================================
    # ■ debug
    # =====================================================
    def debug_rules(self):
        return self.rules