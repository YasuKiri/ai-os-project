from core.decision.engine import DecisionEngine, BusinessCandidate


# =========================================================
# ■ CLUSTER-AWARE DECISION
# =========================================================
class ClusterAwareDecision:

    def __init__(self, decision_engine):
        self.engine = decision_engine

    # =====================================================
    # ■ clusterごとにスコアリング
    # =====================================================
    def score_cluster(self, candidates, cluster_profile):

        total = 0.0

        for c in candidates:

            score = (
                c.pain * cluster_profile.get("pain", 0) +
                c.money * cluster_profile.get("money", 0) +
                c.urgency * cluster_profile.get("urgency", 0) +
                c.clarity * cluster_profile.get("clarity", 0) +
                (1 - c.competition) * cluster_profile.get("competition", 0) +
                (1 - c.execution_cost) * cluster_profile.get("execution_cost", 0)
            )

            total += score

        return total / len(candidates) if candidates else 0

    # =====================================================
    # ■ cluster-aware decision
    # =====================================================
    def decide(self, clusters, market_posts):

        cluster_results = []

        for cluster in clusters:

            indices = cluster["indices"]
            profile = cluster["features"]

            candidates = self._build_candidates(indices, market_posts)

            score = self.score_cluster(candidates, profile)

            cluster_results.append({
                "cluster_id": cluster["cluster_id"],
                "score": score,
                "candidates": candidates,
                "profile": profile
            })

        # best cluster
        best_cluster = max(cluster_results, key=lambda x: x["score"])

        # cluster内で通常DecisionEngine
        final_decision = self.engine.decide(best_cluster["candidates"])

        return {
            "best_cluster": best_cluster,
            "decision": final_decision,
            "cluster_results": cluster_results
        }

    # =====================================================
    # ■ helper
    # =====================================================
    def _build_candidates(self, indices, market_posts):

        candidates = []

        for i in indices[:5]:
            p = market_posts[i]

            candidates.append(
                BusinessCandidate(
                    id=str(i),
                    title=p.get("title", "unknown"),
                    description=p.get("text", "")[:200],
                    pain=float(p.get("pain", 0.5)),
                    money=float(p.get("money", 0.5)),
                    urgency=float(p.get("urgency", 0.5)),
                    clarity=float(p.get("clarity", 0.5)),
                    competition=float(p.get("competition", 0.5)),
                    execution_cost=float(p.get("execution_cost", 0.5)),
                )
            )

        return candidates