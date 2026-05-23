# =========================================================
# ■ SUCCESS GATE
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
# ■ SUCCESS GATE
# =========================================================
class SuccessGate:

    def __init__(self):

        # ================================================
        # ■ THRESHOLDS
        # ================================================
        self.min_roi = 0.55

        self.min_confidence = 0.70

        self.min_priority = 0.55

        self.min_market_score = 0.50

    # ====================================================
    # ■ MAIN
    # ====================================================
    def is_success(
        self,
        mvp_result: dict,
        decision_result: object = None
    ) -> bool:
        """
        MVPが成功可能かを判定
        """

        result = self.evaluate(
            mvp_result,
            decision_result
        )

        return result.get(
            "passed",
            False
        )

    # ====================================================
    # ■ FULL EVALUATION
    # ====================================================
    def evaluate(
        self,
        mvp_result: dict,
        decision_result: object = None
    ) -> dict:

        if not mvp_result:

            return self.build_failure(
                reason="missing_mvp_result"
            )

        try:

            # ============================================
            # ■ INPUTS
            # ============================================
            roi = safe_float(
                mvp_result.get(
                    "roi_score",
                    mvp_result.get(
                        "expected_roi",
                        0.0
                    )
                )
            )

            confidence = safe_float(
                mvp_result.get(
                    "confidence",
                    0.0
                )
            )

            priority_score = safe_float(
                mvp_result.get(
                    "priority_score",
                    0.0
                )
            )

            market_score = safe_float(
                mvp_result.get(
                    "market_score",
                    0.0
                )
            )

            execution_cost = safe_float(
                mvp_result.get(
                    "execution_cost",
                    0.5
                ),
                default=0.5
            )

            competition = safe_float(
                mvp_result.get(
                    "competition",
                    0.5
                ),
                default=0.5
            )

            # ============================================
            # ■ SCORE
            # ============================================
            total_score = (
                roi * 0.35 +
                confidence * 0.25 +
                priority_score * 0.20 +
                market_score * 0.10 +
                (1.0 - execution_cost) * 0.05 +
                (1.0 - competition) * 0.05
            )

            total_score = round(
                total_score,
                3
            )

            # ============================================
            # ■ REASONS
            # ============================================
            passed_reasons = []

            failed_reasons = []

            # ROI
            if roi >= self.min_roi:

                passed_reasons.append(
                    "ROI基準クリア"
                )

            else:

                failed_reasons.append(
                    "ROI不足"
                )

            # CONFIDENCE
            if confidence >= self.min_confidence:

                passed_reasons.append(
                    "確信度が高い"
                )

            else:

                failed_reasons.append(
                    "確信度不足"
                )

            # PRIORITY
            if priority_score >= self.min_priority:

                passed_reasons.append(
                    "優先順位が高い"
                )

            else:

                failed_reasons.append(
                    "優先度不足"
                )

            # MARKET SCORE
            if market_score >= self.min_market_score:

                passed_reasons.append(
                    "市場スコア良好"
                )

            else:

                failed_reasons.append(
                    "市場スコア不足"
                )

            # EXECUTION COST
            if execution_cost <= 0.50:

                passed_reasons.append(
                    "低コストで実行可能"
                )

            else:

                failed_reasons.append(
                    "実行コストが高い"
                )

            # COMPETITION
            if competition <= 0.65:

                passed_reasons.append(
                    "競争優位性あり"
                )

            else:

                failed_reasons.append(
                    "競争が激しい"
                )

            # ============================================
            # ■ PASS LOGIC
            # ============================================
            passed = (
                roi >= self.min_roi and
                confidence >= self.min_confidence and
                total_score >= 0.60
            )

            # ============================================
            # ■ SIGNAL
            # ============================================
            if total_score >= 0.85:

                signal = "ship_now"

            elif total_score >= 0.70:

                signal = "strong_candidate"

            elif total_score >= 0.55:

                signal = "validate_market"

            else:

                signal = "reject"

            # ============================================
            # ■ RETURN
            # ============================================
            return {
                "passed": passed,
                "signal": signal,
                "total_score": total_score,
                "roi_score": roi,
                "confidence": confidence,
                "priority_score": priority_score,
                "market_score": market_score,
                "passed_reasons": passed_reasons,
                "failed_reasons": failed_reasons
            }

        except Exception:

            traceback.print_exc()

            return self.build_failure(
                reason="evaluation_error"
            )

    # ====================================================
    # ■ FAILURE TEMPLATE
    # ====================================================
    def build_failure(
        self,
        reason="unknown"
    ):

        return {
            "passed": False,
            "signal": "reject",
            "total_score": 0.0,
            "roi_score": 0.0,
            "confidence": 0.0,
            "priority_score": 0.0,
            "market_score": 0.0,
            "passed_reasons": [],
            "failed_reasons": [reason]
        }