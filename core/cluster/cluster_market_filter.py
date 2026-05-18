from typing import List, Dict


class ClusterMarketFilter:

    def __init__(self):
        pass

    # =========================================================
    # ■ MAIN FILTER
    # =========================================================
    def apply(self, posts: List[Dict], learning_buffer=None) -> List[Dict]:

        if not posts:
            return []

        filtered = []

        for p in posts:
            item = dict(p)

            pain = float(item.get("pain", 0.5))
            money = float(item.get("money", 0.5))
            urgency = float(item.get("urgency", 0.5))
            clarity = float(item.get("clarity", 0.5))
            competition = float(item.get("competition", 0.5))
            execution_cost = float(item.get("execution_cost", 0.5))

            # =============================================
            # 基本スコア
            # =============================================
            score = (
                pain * 0.25 +
                money * 0.25 +
                urgency * 0.20 +
                clarity * 0.15 -
                competition * 0.10 -
                execution_cost * 0.10
            )

            item["filter_score"] = round(score, 4)

            if score >= 0.20:
                filtered.append(item)

        filtered.sort(
            key=lambda x: x.get("filter_score", 0),
            reverse=True
        )

        return filtered