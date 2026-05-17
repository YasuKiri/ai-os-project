from typing import List, Dict, Any


# =========================================================
# ■ 単体スコア計算（収益圧力モデル・安定版）
# =========================================================
def compute_market_score(post: Dict[str, Any], diff: float = 1.0):

    pain = post.get("pain", 0)
    money = post.get("money", 0)
    urgency = post.get("urgency", 0)
    trend = post.get("trend", 0)

    # =====================================================
    # ■ 収益現実性レイヤー
    # =====================================================
    competition = post.get("competition", 0)     # 高いほどマイナス
    frequency = post.get("frequency", 0)         # 継続需要
    willingness = post.get("willingness", 0)     # 支払い意欲

    # 安全ガード（None対策）
    def safe(x): 
        return x if isinstance(x, (int, float)) else 0

    pain = safe(pain)
    money = safe(money)
    urgency = safe(urgency)
    trend = safe(trend)
    competition = safe(competition)
    frequency = safe(frequency)
    willingness = safe(willingness)

    # =====================================================
    # ■ コア収益スコア（利益に寄せた重み）
    # =====================================================
    base_score = (
        pain * 0.28 +
        money * 0.22 +
        urgency * 0.12 +
        trend * 0.10 +

        # 収益現実性（ここが重要）
        willingness * 0.22 +
        frequency * 0.10 -

        # 競争は強くマイナス
        competition * 0.30
    )

    # =====================================================
    # ■ 正規化（暴走防止）
    # =====================================================
    base_score = max(0.0, min(base_score, 1.0))

    return base_score * diff


# =========================================================
# ■ 市場全体スコア（収益判断エンジン）
# =========================================================
def aggregate_market_posts(posts: List[Dict[str, Any]], diff: float = 1.0):

    if not posts:
        return {
            "score": 0.0,
            "max": 0.0,
            "count": 0,
            "signal": "no_market"
        }

    scores = []

    total_competition = 0.0
    total_willingness = 0.0
    total_frequency = 0.0

    valid_count = 0

    for p in posts:
        try:
            score = compute_market_score(p, diff)
            scores.append(score)

            total_competition += p.get("competition", 0) or 0
            total_willingness += p.get("willingness", 0) or 0
            total_frequency += p.get("frequency", 0) or 0

            valid_count += 1

        except:
            continue

    if valid_count == 0:
        return {
            "score": 0.0,
            "max": 0.0,
            "count": 0,
            "signal": "no_valid_market"
        }

    avg_score = sum(scores) / len(scores)
    max_score = max(scores)

    avg_competition = total_competition / valid_count
    avg_willingness = total_willingness / valid_count
    avg_frequency = total_frequency / valid_count

    # =====================================================
    # ■ 市場タイプ判定（収益軸に統一）
    # =====================================================

    if avg_score > 0.75 and avg_competition < 0.4:
        signal = "undervalued_profit_market"

    elif avg_score > 0.7:
        signal = "hot_market"

    elif avg_willingness > 0.65 and avg_competition < 0.45:
        signal = "high_monetization_niche"

    elif avg_score > 0.45:
        signal = "warm_market"

    else:
        signal = "cold_market"

    return {
        "score": avg_score,
        "max": max_score,
        "count": valid_count,

        # =================================================
        # ■ 収益補助メトリクス
        # =================================================
        "avg_competition": avg_competition,
        "avg_willingness": avg_willingness,
        "avg_frequency": avg_frequency,

        # =================================================
        # ■ 収益シグナル
        # =================================================
        "signal": signal
    }