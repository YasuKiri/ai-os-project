# =========================================================
# ■ ROI ENGINE
# =========================================================

def compute_roi_score(market: dict) -> dict:
    """
    市場のROI期待値を数値化

    → pipeline統合用
    → clusterへ直接統合可能
    → ranking / learning 両対応
    """

    if not market:
        return build_default_result()

    # =====================================================
    # ■ INPUTS
    # =====================================================
    pain = safe_float(
        market.get("pain", 0.5)
    )

    money = safe_float(
        market.get("money", 0.5)
    )

    urgency = safe_float(
        market.get("urgency", 0.5)
    )

    competition = safe_float(
        market.get("competition", 0.5)
    )

    trend = safe_float(
        market.get("trend", 0.5)
    )

    execution_cost = safe_float(
        market.get("execution_cost", 0.5)
    )

    # =====================================================
    # ■ VALUE SCORE
    # =====================================================
    value_score = (
        pain * 0.30 +
        money * 0.30 +
        urgency * 0.15 +
        trend * 0.15 +
        (1.0 - execution_cost) * 0.10
    )

    # =====================================================
    # ■ RISK PENALTY
    # =====================================================
    risk_penalty = (
        competition * 0.30
    )

    # =====================================================
    # ■ FINAL ROI
    # =====================================================
    roi_score = (
        value_score -
        risk_penalty
    )

    roi_score = max(
        0.0,
        min(roi_score, 1.0)
    )

    # =====================================================
    # ■ LEVEL
    # =====================================================
    if roi_score >= 0.75:

        level = "excellent"

    elif roi_score >= 0.60:

        level = "strong"

    elif roi_score >= 0.45:

        level = "medium"

    else:

        level = "weak"

    # =====================================================
    # ■ EXPLANATION
    # =====================================================
    reasons = []

    if pain >= 0.7:
        reasons.append(
            "強い課題（pain高）"
        )

    if money >= 0.7:
        reasons.append(
            "収益化可能性が高い"
        )

    if urgency >= 0.7:
        reasons.append(
            "即時性ニーズあり"
        )

    if trend >= 0.7:
        reasons.append(
            "トレンド性あり"
        )

    if competition >= 0.7:
        reasons.append(
            "競争が激しい"
        )

    if execution_cost <= 0.4:
        reasons.append(
            "低コストで実行可能"
        )

    # =====================================================
    # ■ RETURN
    # =====================================================
    return {
        "roi_score": round(
            roi_score,
            3
        ),

        "roi_level": level,

        "value_score": round(
            value_score,
            3
        ),

        "risk_penalty": round(
            risk_penalty,
            3
        ),

        "reasons": reasons
    }


# =========================================================
# ■ ENRICH ROI
# =========================================================

def enrich_roi(markets):
    """
    市場リストへROI情報を付与

    input:
        [
            market1,
            market2
        ]

    output:
        [
            {
                ...,
                roi_score: 0.72
            }
        ]
    """

    if not markets:
        return []

    enriched = []

    for market in markets:

        try:

            roi_data = compute_roi_score(
                market
            )

            merged = {
                **market,
                **roi_data
            }

            enriched.append(
                merged
            )

        except:

            enriched.append(
                market
            )

    return enriched


# =========================================================
# ■ SAFE FLOAT
# =========================================================

def safe_float(x):

    try:

        return float(x)

    except:

        return 0.5


# =========================================================
# ■ DEFAULT
# =========================================================

def build_default_result():

    return {
        "roi_score": 0.5,
        "roi_level": "unknown",
        "value_score": 0.5,
        "risk_penalty": 0.0,
        "reasons": [
            "insufficient_data"
        ]
    }