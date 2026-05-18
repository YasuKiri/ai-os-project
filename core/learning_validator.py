import numpy as np


# =========================================================
# ■ LEARNING VALIDATOR
# =========================================================
class LearningValidator:

    def __init__(self):
        self.keys = [
            "pain",
            "money",
            "urgency",
            "clarity",
            "competition",
            "execution_cost"
        ]

    # =====================================================
    # ■ ① 成功 vs 失敗の差分検証
    # =====================================================
    def compare_success_fail(self, logs: list):

        success = [l for l in logs if l.get("success") is True]
        fail = [l for l in logs if l.get("success") is False]

        if len(success) < 3 or len(fail) < 3:
            print("⚠️ Not enough data")
            return None

        print("\n📊 ===== SUCCESS vs FAIL =====")

        result = {}

        for k in self.keys:

            s_vals = [l["features"].get(k, 0) for l in success]
            f_vals = [l["features"].get(k, 0) for l in fail]

            s_avg = np.mean(s_vals)
            f_avg = np.mean(f_vals)

            diff = s_avg - f_avg

            result[k] = diff

            print(f"{k:18} | success={s_avg:.3f} fail={f_avg:.3f} diff={diff:.3f}")

        return result

    # =====================================================
    # ■ ② ROIとの相関チェック
    # =====================================================
    def roi_correlation(self, logs: list):

        print("\n📊 ===== ROI CORRELATION =====")

        result = {}

        for k in self.keys:

            x = []
            y = []

            for l in logs:
                f = l.get("features", {})
                roi = l.get("roi", 0)

                x.append(f.get(k, 0))
                y.append(roi)

            if len(x) < 3:
                continue

            corr = np.corrcoef(x, y)[0, 1]

            result[k] = corr

            print(f"{k:18} | corr={corr:.3f}")

        return result

    # =====================================================
    # ■ ③ 重みとの整合性チェック
    # =====================================================
    def weight_alignment(self, logs: list, weights: dict):

        print("\n📊 ===== WEIGHT ALIGNMENT =====")

        diff = self.compare_success_fail(logs)

        if not diff:
            return None

        alignment_score = {}

        for k in self.keys:

            w = weights.get(k, 0)
            d = diff.get(k, 0)

            # 正方向一致しているか
            alignment = w * d

            alignment_score[k] = alignment

            print(f"{k:18} | weight={w:.3f} diff={d:.3f} align={alignment:.3f}")

        total = sum(alignment_score.values())

        print(f"\n🧠 TOTAL ALIGNMENT SCORE: {total:.3f}")

        if total > 0:
            print("✅ Learning direction is CORRECT")
        else:
            print("❌ Learning direction is WRONG or noisy")

        return alignment_score

    # =====================================================
    # ■ ④ フル検証（これだけ呼べばOK）
    # =====================================================
    def run_all(self, logs: list, weights: dict):

        print("\n==============================")
        print("🧠 LEARNING VALIDATION START")
        print("==============================")

        self.compare_success_fail(logs)
        self.roi_correlation(logs)
        self.weight_alignment(logs, weights)

        print("\n==============================")
        print("🧠 VALIDATION END")
        print("==============================")