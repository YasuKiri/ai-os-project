from typing import List, Dict, Any

from core.market_scorer import aggregate_market_posts
from core.semantic_ranker import rank_posts_by_meaning

from core.cluster_labeler import label_cluster
from core.cluster_competitor import compare_clusters
from core.market_debate import run_market_debate
from core.mvp_generator import generate_mvp


# =========================================================
# ■ MARKET ENGINE（FINAL EVOLUTION VERSION）
# =========================================================
def run_market_engine(
    client,
    text: str,
    diff: float,
    market_posts: List[Dict[str, Any]] = None
) -> Dict[str, Any]:

    market_posts = market_posts or []

    # =====================================================
    # ■ 空データ防御
    # =====================================================
    if not isinstance(market_posts, list) or len(market_posts) == 0:
        return {
            "ranked": [],
            "final_markets": [],
            "debate": None,
            "mvp": None,
            "meta": {
                "market_score": 0.0,
                "market_type": "empty",
                "competition": 0.0,
                "willingness": 0.0,
                "diff": diff
            }
        }

    try:
        # =====================================================
        # ■ 市場シグナル統合
        # =====================================================
        market_signal = aggregate_market_posts(market_posts, diff) or {}

        market_score = float(market_signal.get("score", 0.0))
        market_type = market_signal.get("signal", "unknown")

        avg_competition = float(market_signal.get("avg_competition", 0.0))
        avg_willingness = float(market_signal.get("avg_willingness", 0.0))

        # =====================================================
        # ■ ★重要：市場圧力 → 意味ランキング補正係数
        # =====================================================
        # ここが「収益AI化」のコア
        market_pressure = 1 + min(market_score, 1.0) * 0.7

        adjusted_diff = float(diff) * market_pressure

        # =====================================================
        # ■ ranking（意味ベース完全委任）
        # =====================================================
        ranked = rank_posts_by_meaning(
            market_posts,
            diff=adjusted_diff
        ) or []

        if not isinstance(ranked, list):
            ranked = []

        # =====================================================
        # ■ clustering前処理
        # =====================================================
        for r in ranked[:5]:
            try:
                r["label"] = label_cluster(client, r.get("raw_posts", []))
            except:
                r["label"] = "unknown"

        # =====================================================
        # ■ cluster比較
        # =====================================================
        final_markets = compare_clusters(client, ranked[:5]) or []

        if not isinstance(final_markets, list):
            final_markets = []

        # =====================================================
        # ■ debate（市場意思決定）
        # =====================================================
        try:
            debate_result = run_market_debate(client, final_markets)
        except:
            debate_result = None

        # =====================================================
        # ■ MVP生成（収益仮説）
        # =====================================================
        try:
            mvp_result = generate_mvp(client, debate_result, final_markets)
        except:
            mvp_result = {"error": "mvp_failed"}

        # =====================================================
        # ■ META（分析・学習用）
        # =====================================================
        meta = {
            "market_score": market_score,
            "market_type": market_type,
            "competition": avg_competition,
            "willingness": avg_willingness,
            "diff": adjusted_diff,

            # ★追加（重要）
            "market_pressure": market_pressure,
            "rank_count": len(ranked),
            "cluster_count": len(final_markets)
        }

        return {
            "ranked": ranked,
            "final_markets": final_markets,
            "debate": debate_result,
            "mvp": mvp_result,
            "meta": meta
        }

    except Exception as e:
        return {
            "ranked": [],
            "final_markets": [],
            "debate": None,
            "mvp": None,
            "meta": {
                "error": str(e),
                "market_score": 0.0,
                "market_type": "error",
                "competition": 0.0,
                "willingness": 0.0,
                "diff": diff
            }
        }