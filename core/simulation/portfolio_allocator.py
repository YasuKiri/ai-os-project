# core/simulation/portfolio_allocator.py

class PortfolioAllocator:

    def __init__(self):

        # clusterごとの資源配分戦略
        self.allocations = {
            0: 0.5,  # SaaS → 安定集中
            1: 0.3,  # Viral → 分散
            2: 0.7   # Fast Cash → 集中
        }

    def allocate(self, cluster_id: int, ranked_items: list):

        budget_ratio = self.allocations.get(cluster_id, 0.5)

        total = len(ranked_items)
        if total == 0:
            return []

        # 上位N件だけ採用
        top_n = max(1, int(total * budget_ratio))

        selected = ranked_items[:top_n]

        portfolio = []

        for i, item in enumerate(selected):
            portfolio.append({
                "rank": i,
                "item": item["item"],
                "score": item["score"],
                "allocation_weight": round(1 / (i + 1), 3)
            })

        return portfolio