class SuccessGate:

    def is_success(self, mvp_result: dict, decision_result: object) -> bool:
        """
        MVPが成功したかどうかの判定
        """

        if not mvp_result:
            return False

        # 仮ルール（後で学習で進化する）
        roi = mvp_result.get("expected_roi", 0)
        confidence = mvp_result.get("confidence", 0)

        if roi > 0.5 and confidence > 0.75:
            return True

        return False