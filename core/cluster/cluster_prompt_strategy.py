# core/cluster/cluster_prompt_strategy.py

from typing import Dict, List


# =========================================================
# ■ 旧コード互換用（重要）
# cluster_persona_engine.py から importされる
# =========================================================
CLUSTER_PROMPTS = {
    0: """
You are a conservative SaaS business strategist.
Prioritize stable SaaS opportunities.
""",
    1: """
You are an aggressive startup hunter.
Prioritize high-growth opportunities.
""",
    2: """
You are a fast execution profit hunter.
Prioritize quick monetization ideas.
"""
}


class ClusterPromptStrategy:

    def __init__(self):
        pass

    # =========================================================
    # ■ cluster 0：安定SaaS型
    # =========================================================
    def safe_saas_strategy(self):
        return {
            "system_prompt": CLUSTER_PROMPTS[0],

            "scoring_bias": {
                "clarity": 1.3,
                "competition": -1.5,
                "execution_cost": -1.2,
                "urgency": 0.8,
                "money": 1.1,
                "pain": 1.0
            },

            "market_filter": {
                "min_clarity": 0.6,
                "max_competition": 0.5
            }
        }

    # =========================================================
    # ■ cluster 1：成長型
    # =========================================================
    def high_risk_high_return_strategy(self):
        return {
            "system_prompt": CLUSTER_PROMPTS[1],

            "scoring_bias": {
                "pain": 1.5,
                "money": 1.3,
                "urgency": 1.4,
                "competition": 0.2,
                "execution_cost": 0.8,
                "clarity": 0.9
            },

            "market_filter": {
                "min_pain": 0.7
            }
        }

    # =========================================================
    # ■ cluster 2：即金型
    # =========================================================
    def fast_cash_strategy(self):
        return {
            "system_prompt": CLUSTER_PROMPTS[2],

            "scoring_bias": {
                "execution_cost": -2.0,
                "urgency": 2.0,
                "money": 1.2,
                "clarity": 1.0,
                "competition": 0.5,
                "pain": 1.0
            },

            "market_filter": {
                "max_execution_cost": 0.5
            }
        }

    # =========================================================
    # ■ API
    # =========================================================
    def get(self, cluster_id: int):
        if cluster_id == 0:
            return self.safe_saas_strategy()

        if cluster_id == 1:
            return self.high_risk_high_return_strategy()

        if cluster_id == 2:
            return self.fast_cash_strategy()

        return self.safe_saas_strategy()

    # =========================================================
    # ■ APPLY
    # =========================================================
    def apply(self, cluster_id: int, market_posts: List[Dict]):
        strategy = self.get(cluster_id)

        bias = strategy["scoring_bias"]
        filter_rule = strategy["market_filter"]

        filtered = []

        for p in market_posts:
            p = dict(p)

            # -------------------------
            # filter
            # -------------------------
            if "min_clarity" in filter_rule:
                if p.get("clarity", 0) < filter_rule["min_clarity"]:
                    continue

            if "max_competition" in filter_rule:
                if p.get("competition", 0) > filter_rule["max_competition"]:
                    continue

            if "min_pain" in filter_rule:
                if p.get("pain", 0) < filter_rule["min_pain"]:
                    continue

            if "max_execution_cost" in filter_rule:
                if p.get("execution_cost", 0) > filter_rule["max_execution_cost"]:
                    continue

            # -------------------------
            # bias
            # -------------------------
            for k, v in bias.items():
                if k in p:
                    p[k] = float(p.get(k, 0.5)) * (1.0 + v * 0.1)

            p["cluster_system_prompt"] = strategy["system_prompt"]

            filtered.append(p)

        return filtered