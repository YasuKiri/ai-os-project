# core/portfolio/portfolio_allocator.py

from typing import List, Dict


class PortfolioAllocator:

    def __init__(self):

        # =====================================================
        # ■ cluster別リスク許容度
        # =====================================================
        self.risk_profile = {
            0: 0.6,   # SaaS型
            1: 0.8,   # 成長型
            2: 0.4,   # 安全型
        }

    # =====================================================
    # ■ allocate
    # =====================================================
    def allocate(self, cluster_id: int, scored_items: List[Dict]):

        if not scored_items:
            return []

        risk_tolerance = self.risk_profile.get(cluster_id, 0.5)

        allocations = []

        # =================================================
        # ■ score調整
        # =================================================
        for entry in scored_items:

            item = entry.get("item", {})
            base_score = float(entry.get("score", 0.0))

            # risk fallback
            risk = float(entry.get("risk", 0.3))

            adjusted_score = base_score * (1 - risk * (1 - risk_tolerance))

            allocations.append({
                "item": item,
                "score": round(adjusted_score, 4)
            })

        # =================================================
        # ■ sort
        # =================================================
        allocations = sorted(
            allocations,
            key=lambda x: x["score"],
            reverse=True
        )

        return allocations