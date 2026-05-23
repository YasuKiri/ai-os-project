# =========================================================
# ■ MVP RANKER
# =========================================================

import traceback


# =========================================================
# ■ SAFE FLOAT
# =========================================================
def safe_float(x, default=0.0):

    try:
        return float(x)

    except:
        return default


# =========================================================
# ■ BUILD INVESTMENT SIGNAL
# =========================================================
def build_investment_signal(roi):

    if roi >= 0.85:
        return "hypergrowth"

    elif roi >= 0.70:
        return "scale_candidate"

    elif roi >= 0.55:
        return "test_candidate"

    elif roi >= 0.40:
        return "experimental"

    return "low_priority"


# =========================================================
# ■ BUILD EXECUTION SPEED
# =========================================================
def build_execution_speed(execution_cost):

    if execution_cost <= 0.30:
        return "fast"

    elif execution_cost <= 0.60:
        return "medium"

    return "slow"


# =========================================================
# ■ BUILD SUMMARY
# =========================================================
def build_summary(market):

    roi = market.get(
        "roi_score",
        0.0
    )

    signal = market.get(
        "investment_signal",
        "unknown"
    )

    reasons = market.get(
        "reasons",
        []
    )

    top_reasons = ",".join(
        reasons[:3]
    )

    return (
        f"ROI={roi} "
        f"/ signal={signal} "
        f"/ reasons={top_reasons}"
    )


# =========================================================
# ■ BUILD PRIORITY SCORE
# =========================================================
def build_priority_score(market):

    roi = safe_float(
        market.get(
            "roi_score",
            0.0
        )
    )

    market_score = safe_float(
        market.get(
            "market_score",
            0.5
        ),
        default=0.5
    )

    trend = safe_float(
        market.get(
            "trend",
            0.5
        ),
        default=0.5
    )

    urgency = safe_float(
        market.get(
            "urgency",
            0.5
        ),
        default=0.5
    )

    return round(
        (
            roi * 0.55 +
            market_score * 0.20 +
            trend * 0.15 +
            urgency * 0.10
        ),
        3
    )


# =========================================================
# ■ RANK MVPs
# =========================================================
def rank_mvps(markets):
    """
    ROI順に市場を並び替える
    """

    if not markets:
        return []

    try:

        ranked = sorted(
            markets,
            key=lambda x: (
                safe_float(
                    x.get(
                        "roi_score",
                        0.0
                    )
                )
            ),
            reverse=True
        )

        enriched = []

        for idx, market in enumerate(ranked):

            try:

                m = dict(market)

                # =========================================
                # ■ ROI
                # =========================================
                roi = safe_float(
                    m.get(
                        "roi_score",
                        0.0
                    )
                )

                # =========================================
                # ■ RANK
                # =========================================
                m["rank"] = idx + 1

                # =========================================
                # ■ INVESTMENT SIGNAL
                # =========================================
                signal = build_investment_signal(
                    roi
                )

                m["investment_signal"] = signal

                # =========================================
                # ■ PRIORITY SCORE
                # =========================================
                m["priority_score"] = (
                    build_priority_score(m)
                )

                # =========================================
                # ■ EXECUTION SPEED
                # =========================================
                execution_cost = safe_float(
                    m.get(
                        "execution_cost",
                        0.5
                    ),
                    default=0.5
                )

                m["execution_speed"] = (
                    build_execution_speed(
                        execution_cost
                    )
                )

                # =========================================
                # ■ MVP STATUS
                # =========================================
                if roi >= 0.80:

                    m["mvp_status"] = (
                        "build_immediately"
                    )

                elif roi >= 0.65:

                    m["mvp_status"] = (
                        "validate_fast"
                    )

                elif roi >= 0.50:

                    m["mvp_status"] = (
                        "test_market"
                    )

                else:

                    m["mvp_status"] = (
                        "monitor_only"
                    )

                # =========================================
                # ■ SUMMARY
                # =========================================
                m["summary"] = build_summary(
                    m
                )

                enriched.append(m)

            except:

                traceback.print_exc()

                enriched.append(
                    market
                )

        return enriched

    except Exception:

        traceback.print_exc()

        return markets


# =========================================================
# ■ GET TOP MVP
# =========================================================
def get_top_mvp(markets):

    ranked = rank_mvps(
        markets
    )

    if not ranked:
        return None

    return ranked[0]


# =========================================================
# ■ FILTER HIGH ROI
# =========================================================
def filter_high_roi_markets(
    markets,
    threshold=0.6
):

    if not markets:
        return []

    results = []

    for market in markets:

        try:

            roi = safe_float(
                market.get(
                    "roi_score",
                    0.0
                )
            )

            if roi >= threshold:

                results.append(
                    market
                )

        except:
            pass

    return results


# =========================================================
# ■ FILTER BUILD NOW
# =========================================================
def filter_build_now_markets(
    markets
):

    if not markets:
        return []

    results = []

    for market in markets:

        try:

            signal = market.get(
                "investment_signal",
                ""
            )

            if signal in [
                "hypergrowth",
                "scale_candidate"
            ]:

                results.append(
                    market
                )

        except:
            pass

    return results


# =========================================================
# ■ BUILD ROI REPORT
# =========================================================
def build_roi_report(
    markets
):

    if not markets:
        return "ROI report unavailable"

    lines = []

    for market in markets[:5]:

        try:

            lines.append(
                f"[#{market.get('rank', '-')}] "
                f"{market.get('label', 'unknown')} | "
                f"ROI={market.get('roi_score', 0)} | "
                f"{market.get('investment_signal', 'unknown')} | "
                f"{market.get('execution_speed', 'unknown')}"
            )

        except:
            pass

    return "\n".join(lines)