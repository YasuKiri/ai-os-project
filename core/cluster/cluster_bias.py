from typing import List, Dict


def apply_cluster_bias(market_posts: List[dict], clusters: List[dict]):

    if not clusters:
        return market_posts

    enriched = []

    for i, p in enumerate(market_posts):
        c = clusters[i % len(clusters)]

        success_rate = c.get("success_rate", 0.5)
        avg_roi = c.get("avg_roi", 0.0)

        cluster_score = success_rate * 0.7 + avg_roi * 0.3

        p = dict(p)
        p["cluster_score"] = cluster_score

        # ★意思決定に直接影響
        boost = 0.7 + cluster_score * 0.6

        for k in ["pain", "money", "urgency"]:
            p[k] = float(p.get(k, 0.5)) * boost

        enriched.append(p)

    return enriched