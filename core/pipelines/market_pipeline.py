import traceback

from core.market_scorer import aggregate_market_posts
from core.semantic_ranker import rank_posts_by_meaning
from core.ranking_cleaner import clean_rankings

from core.cluster.cluster_labeler import label_cluster
from core.cluster.cluster_competitor import compare_clusters

from core.market_debate import run_market_debate
from core.mvp_generator import generate_mvp


# =========================================================
# ■ MARKET PIPELINE
# =========================================================
def run_market_pipeline(client, text, diff, market_posts=None):

    market_posts = market_posts or []

    try:

        # =====================================================
        # ■ MARKET SIGNAL
        # =====================================================
        market_signal = aggregate_market_posts(
            market_posts,
            diff
        ) or {}

        market_score = float(
            market_signal.get("score", 0.0)
        )

        market_type = market_signal.get(
            "signal",
            "unknown"
        )

        # =====================================================
        # ■ SEMANTIC RANKING
        # =====================================================
        ranked = rank_posts_by_meaning(
            market_posts,
            diff=diff
        ) or []

        ranked = clean_rankings(
            ranked
        ) or []

        # =====================================================
        # ■ CLUSTER LABELING
        # =====================================================
        for r in ranked[:5]:

            try:

                r["label"] = label_cluster(
                    client,
                    r.get("raw_posts", [])
                )

            except:

                traceback.print_exc()

                r["label"] = "unknown"

        # =====================================================
        # ■ CLUSTER COMPARISON
        # =====================================================
        final_markets = compare_clusters(
            client,
            ranked[:5]
        ) or []

        # =====================================================
        # ■ MARKET DEBATE
        # =====================================================
        try:

            debate_result = run_market_debate(
                client,
                final_markets
            )

        except:

            traceback.print_exc()

            debate_result = None

        # =====================================================
        # ■ MVP GENERATION
        # =====================================================
        try:

            mvp_result = generate_mvp(
                client,
                debate_result,
                final_markets
            )

        except:

            traceback.print_exc()

            mvp_result = {}

        # =====================================================
        # ■ META
        # =====================================================
        meta = {
            "market_score": market_score,
            "market_type": market_type,
            "rank_count": len(ranked)
        }

        # =====================================================
        # ■ RETURN
        # =====================================================
        return (
            ranked,
            final_markets,
            debate_result,
            mvp_result,
            meta
        )

    except Exception:

        traceback.print_exc()

        return (
            [],
            [],
            None,
            None,
            {
                "market_score": 0.0,
                "market_type": "error"
            }
        )