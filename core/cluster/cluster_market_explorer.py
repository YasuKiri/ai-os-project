from typing import List, Dict


class ClusterMarketExplorer:

    def __init__(self):
        self.strategies = {
            0: self.saas_explorer(),
            1: self.viral_explorer(),
            2: self.fast_cash_explorer()
        }

    # =====================================================
    # ■ cluster 0：安定SaaS探索
    # =====================================================
    def saas_explorer(self):
        return {
            "query_bias": [
                "workflow automation",
                "subscription tool",
                "B2B SaaS pain"
            ],
            "filter": {
                "min_pain": 0.6,
                "min_clarity": 0.6,
                "max_competition": 0.6,
                "min_money": 0.5
            }
        }

    # =====================================================
    # ■ cluster 1：バズ探索
    # =====================================================
    def viral_explorer(self):
        return {
            "query_bias": [
                "trending problem",
                "viral app idea",
                "AI trend startup"
            ],
            "filter": {
                "min_pain": 0.5,
                "min_urgency": 0.6
            }
        }

    # =====================================================
    # ■ cluster 2：即金探索
    # =====================================================
    def fast_cash_explorer(self):
        return {
            "query_bias": [
                "make money fast",
                "freelance demand",
                "quick solution market"
            ],
            "filter": {
                "max_execution_cost": 0.5,
                "min_urgency": 0.7
            }
        }

    # =====================================================
    # ■ GET
    # =====================================================
    def get(self, cluster_id: int):
        return self.strategies.get(cluster_id, self.strategies[0])

    # =====================================================
    # ■ TRANSFORM
    # =====================================================
    def transform(self, cluster_id: int, posts: List[Dict]) -> List[Dict]:

        if not posts:
            return []

        strategy = self.get(cluster_id)
        rules = strategy.get("filter", {})

        filtered = []

        for p in posts:
            p = dict(p)

            if "min_pain" in rules and p.get("pain", 0.5) < rules["min_pain"]:
                continue

            if "min_clarity" in rules and p.get("clarity", 0.5) < rules["min_clarity"]:
                continue

            if "max_competition" in rules and p.get("competition", 0.5) > rules["max_competition"]:
                continue

            if "min_money" in rules and p.get("money", 0.5) < rules["min_money"]:
                continue

            if "min_urgency" in rules and p.get("urgency", 0.5) < rules["min_urgency"]:
                continue

            if "max_execution_cost" in rules and p.get("execution_cost", 0.5) > rules["max_execution_cost"]:
                continue

            filtered.append(p)

        return filtered