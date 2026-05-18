# core/market_simulator.py

class MarketSimulator:

    def simulate(self, cluster_id, candidates):

        results = []

        for c in candidates:

            score = (
                c.pain * 0.3 +
                c.money * 0.3 +
                c.urgency * 0.2 +
                c.clarity * 0.2 -
                c.competition * 0.3
            )

            # cluster補正
            if cluster_id == 0:
                score *= 0.9
            elif cluster_id == 1:
                score *= 1.2
            elif cluster_id == 2:
                score *= 1.1

            results.append(score)

        avg = sum(results) / len(results) if results else 0

        return {
            "cluster_id": cluster_id,
            "expected_roi": avg,
            "pass": avg > 0.55
        }