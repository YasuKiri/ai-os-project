# =========================================================
# ■ EXECUTION ENGINE
# =========================================================

def compute_execution_score(
    market: dict
) -> dict:
    """
    実装可能性を数値化する

    目的:
    - 本当に作れるか
    - 1人開発可能か
    - AI自動化しやすいか
    - 初速を出せるか

    を評価する
    """

    if not market:
        return build_default_result()

    # =====================================================
    # ■ INPUTS
    # =====================================================
    ai_fit = safe_float(
        market.get("ai_fit", 0.5)
    )

    distribution = safe_float(
        market.get("distribution", 0.5)
    )

    build_speed = safe_float(
        market.get("build_speed", 0.5)
    )

    automation = safe_float(
        market.get("automation", 0.5)
    )

    technical_difficulty = safe_float(
        market.get(
            "technical_difficulty",
            0.5
        )
    )

    dependency_risk = safe_float(
        market.get(
            "dependency_risk",
            0.5
        )
    )

    # =====================================================
    # ■ EXECUTION SCORE
    # =====================================================
    execution_score = (
        ai_fit * 0.25 +
        distribution * 0.20 +
        build_speed * 0.20 +
        automation * 0.20 +
        (1.0 - technical_difficulty) * 0.10 +
        (1.0 - dependency_risk) * 0.05
    )

    execution_score = max(
        0.0,
        min(execution_score, 1.0)
    )

    # =====================================================
    # ■ LEVEL
    # =====================================================
    if execution_score >= 0.75:
        level = "easy"

    elif execution_score >= 0.60:
        level = "buildable"

    elif execution_score >= 0.45:
        level = "medium"

    else:
        level = "hard"

    # =====================================================
    # ■ REASONS
    # =====================================================
    reasons = []

    if ai_fit >= 0.7:
        reasons.append(
            "AIとの相性が良い"
        )

    if automation >= 0.7:
        reasons.append(
            "自動化しやすい"
        )

    if build_speed >= 0.7:
        reasons.append(
            "短期開発が可能"
        )

    if distribution >= 0.7:
        reasons.append(
            "集客導線を作りやすい"
        )

    if technical_difficulty >= 0.7:
        reasons.append(
            "技術難易度が高い"
        )

    if dependency_risk >= 0.7:
        reasons.append(
            "外部依存リスクあり"
        )

    # =====================================================
    # ■ RETURN
    # =====================================================
    return {
        "execution_score": round(
            execution_score,
            3
        ),

        "execution_level": level,

        "execution_reasons": reasons
    }


# =========================================================
# ■ ENRICH EXECUTION
# =========================================================

def enrich_execution(
    markets
):
    """
    市場群へExecution情報を埋め込む
    """

    if not markets:
        return []

    enriched = []

    for market in markets:

        try:

            execution_data = (
                compute_execution_score(
                    market
                )
            )

            merged = {
                **market,
                **execution_data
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
        "execution_score": 0.5,
        "execution_level": "unknown",
        "execution_reasons": [
            "insufficient_data"
        ]
    }