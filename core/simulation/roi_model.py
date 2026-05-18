# core/simulation/roi_model.py

class ROISimulator:

    def __init__(self):

        # =====================================================
        # ■ cluster別ROI重み
        # =====================================================
        self.weights = {
            0: {  # SaaS（安定）
                "money": 1.4,
                "clarity": 1.3,
                "competition": -1.2,
                "execution_cost": -1.0,
                "urgency": 0.8,
                "pain": 1.0
            },
            1: {  # バズ
                "pain": 1.5,
                "urgency": 1.4,
                "money": 1.0,
                "clarity": 0.8,
                "competition": 0.5
            },
            2: {  # 即金
                "money": 1.6,
                "execution_cost": -1.4,
                "urgency": 1.2,
                "pain": 1.0
            }
        }

    # =========================================================
    # ■ ROI計算
    # =========================================================
    def score(self, cluster_id: int, item: dict) -> float:

        w = self.weights.get(cluster_id, {})

        pain = float(item.get("pain", 0.5))
        money = float(item.get("money", 0.5))
        urgency = float(item.get("urgency", 0.5))
        clarity = float(item.get("clarity", 0.5))
        competition = float(item.get("competition", 0.5))
        execution_cost = float(item.get("execution_cost", 0.5))

        roi = 0.0

        roi += pain * w.get("pain", 1.0)
        roi += money * w.get("money", 1.0)
        roi += urgency * w.get("urgency", 1.0)
        roi += clarity * w.get("clarity", 1.0)
        roi += competition * w.get("competition", 0.0)
        roi += execution_cost * w.get("execution_cost", 0.0)

        return round(roi, 4)

    # =========================================================
    # ■ batch simulation
    # =========================================================
    def simulate(self, cluster_id: int, items: list):

        results = []

        for i, item in enumerate(items):

            roi = self.score(cluster_id, item)

            results.append({
                "item": item,
                "roi": roi
            })

        # =====================================================
        # ■ sort（最重要）
        # =====================================================
        results = sorted(results, key=lambda x: x["roi"], reverse=True)

        return {
            "results": results,
            "best_roi": results[0]["roi"] if results else 0,
            "top_item": results[0] if results else None
        }