import traceback


# =========================================================
# ■ SELF EVOLUTION ENGINE
# =========================================================

class SelfEvolution:

    def evolve(
        self,
        final_markets,
        success=True
    ):
        """
        成功/失敗から市場特徴を学習する
        """

        if not final_markets:
            return self.build_empty_result()

        try:

            result = {
                "success": success,
                "patterns": [],
                "weight_updates": {},
                "insights": []
            }

            for market in final_markets[:5]:

                try:

                    label = market.get(
                        "label",
                        "unknown"
                    )

                    roi_score = float(
                        market.get(
                            "roi_score",
                            0.0
                        )
                    )

                    execution_score = float(
                        market.get(
                            "execution_score",
                            0.0
                        )
                    )

                    trend = float(
                        market.get(
                            "trend",
                            0.5
                        )
                    )

                    competition = float(
                        market.get(
                            "competition",
                            0.5
                        )
                    )

                    pain = float(
                        market.get(
                            "pain",
                            0.5
                        )
                    )

                    # =====================================
                    # ■ PATTERN DETECTION
                    # =====================================
                    detected_patterns = []

                    if roi_score >= 0.7:
                        detected_patterns.append(
                            "high_roi"
                        )

                    if execution_score >= 0.7:
                        detected_patterns.append(
                            "easy_execution"
                        )

                    if trend >= 0.7:
                        detected_patterns.append(
                            "trend_market"
                        )

                    if pain >= 0.7:
                        detected_patterns.append(
                            "strong_pain"
                        )

                    if competition <= 0.4:
                        detected_patterns.append(
                            "low_competition"
                        )

                    result["patterns"].append({
                        "market": label,
                        "patterns": detected_patterns
                    })

                    # =====================================
                    # ■ WEIGHT LEARNING
                    # =====================================
                    adjustment = 0.03

                    if not success:
                        adjustment *= -1

                    # ROI
                    result["weight_updates"][
                        "roi_weight"
                    ] = round(
                        roi_score * adjustment,
                        4
                    )

                    # EXECUTION
                    result["weight_updates"][
                        "execution_weight"
                    ] = round(
                        execution_score * adjustment,
                        4
                    )

                    # TREND
                    result["weight_updates"][
                        "trend_weight"
                    ] = round(
                        trend * adjustment,
                        4
                    )

                    # =====================================
                    # ■ INSIGHTS
                    # =====================================
                    if success:

                        if (
                            roi_score >= 0.7 and
                            execution_score >= 0.7
                        ):

                            result["insights"].append(
                                f"{label}: "
                                f"高ROIかつ実装容易"
                            )

                        if competition <= 0.4:

                            result["insights"].append(
                                f"{label}: "
                                f"低競争市場"
                            )

                    else:

                        if competition >= 0.7:

                            result["insights"].append(
                                f"{label}: "
                                f"競争過多"
                            )

                        if execution_score <= 0.4:

                            result["insights"].append(
                                f"{label}: "
                                f"実装難易度高"
                            )

                except:

                    traceback.print_exc()

            return result

        except:

            traceback.print_exc()

            return self.build_empty_result()

    # =====================================================
    # ■ EMPTY RESULT
    # =====================================================
    def build_empty_result(self):

        return {
            "success": False,
            "patterns": [],
            "weight_updates": {},
            "insights": []
        }