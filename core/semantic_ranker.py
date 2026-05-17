from typing import List, Dict, Any


# =========================================================
# ■ MEANING-BASED RANKING ENGINE（FINAL + LEARNING VERSION）
# =========================================================
def rank_posts_by_meaning(
    posts: List[Dict[str, Any]],
    diff: float = 1.0,
    success_feedback: Dict[str, Any] = None  # ★追加（学習）
) -> List[Dict[str, Any]]:

    success_feedback = success_feedback or {}

    ranked = []

    # =====================================================
    # ■ 成功学習パラメータ（安全デフォルト）
    # =====================================================
    success_bias = success_feedback.get("success_bias", 1.0)
    keyword_boost = success_feedback.get("keyword_boost", {})

    for p in posts:

        text = (p.get("text") or "")
        text_lower = text.lower()

        # =====================================================
        # ■ 安全キャスト
        # =====================================================
        pain = safe_float(p.get("pain", 0))
        money = safe_float(p.get("money", 0))
        urgency = safe_float(p.get("urgency", 0))

        # =====================================================
        # ■ 意味構造抽出
        # =====================================================
        semantic = {
            "problem_clarity": detect_clarity(text_lower),
            "solution_gap": detect_gap(text_lower),
            "intent_strength": detect_intent(text_lower),
            "monetizable": detect_monetization(text_lower),
            "concreteness": detect_concreteness(text_lower),
        }

        # =====================================================
        # ■ 成功フィードバック反映（重要）
        # =====================================================
        boost = 0.0
        for k, v in keyword_boost.items():
            if k in text_lower:
                boost += float(v)

        # =====================================================
        # ■ ベーススコア
        # =====================================================
        base_score = (
            pain * 0.18 +
            money * 0.20 +
            urgency * 0.12 +
            semantic["problem_clarity"] * 0.18 +
            semantic["solution_gap"] * 0.15 +
            semantic["intent_strength"] * 0.12 +
            semantic["monetizable"] * 0.10 +
            semantic["concreteness"] * 0.05
        )

        # =====================================================
        # ■ 相互作用（意味の深さ）
        # =====================================================
        interaction = (
            (pain * semantic["intent_strength"]) * 0.5 +
            (money * semantic["monetizable"]) * 0.5
        )

        # =====================================================
        # ■ ノイズ抑制
        # =====================================================
        noise_penalty = detect_noise_penalty(text_lower)

        # =====================================================
        # ■ 最終スコア（学習反映）
        # =====================================================
        final_score = (base_score + interaction) * diff

        # ★成功学習バイアス
        final_score *= success_bias

        # ★キーワードブースト
        final_score += boost

        # ノイズ反映
        final_score *= (1 - noise_penalty)

        # clamp
        final_score = clamp(final_score, 0.0, 1.0)

        ranked.append({
            "text": text,
            "pain": pain,
            "money": money,
            "urgency": urgency,
            "semantic": semantic,
            "final_score": round(final_score, 4)
        })

    return sorted(ranked, key=lambda x: x["final_score"], reverse=True)


# =========================================================
# ■ SAFE UTIL
# =========================================================
def safe_float(v: Any) -> float:
    try:
        return float(v)
    except:
        return 0.0


def clamp(v: float, min_v: float, max_v: float) -> float:
    return max(min_v, min(v, max_v))


# =========================================================
# ■ MEANING DETECTORS
# =========================================================
def detect_clarity(text: str) -> float:
    keywords = ["困っている", "悩み", "問題", "できない", "わからない"]
    return min(sum(k in text for k in keywords) * 0.25, 1.0)


def detect_gap(text: str) -> float:
    keywords = ["まだ", "解決されていない", "不足", "難しい", "改善"]
    return min(sum(k in text for k in keywords) * 0.25, 1.0)


def detect_intent(text: str) -> float:
    keywords = ["やりたい", "始めたい", "探している", "方法", "どうすれば"]
    return min(sum(k in text for k in keywords) * 0.25, 1.0)


def detect_monetization(text: str) -> float:
    keywords = ["稼ぐ", "収益", "ビジネス", "副業", "売上", "利益"]
    return min(sum(k in text for k in keywords) * 0.25, 1.0)


def detect_concreteness(text: str) -> float:
    keywords = ["方法", "手順", "ステップ", "具体的", "やり方"]
    return min(sum(k in text for k in keywords) * 0.2, 1.0)


# =========================================================
# ■ NOISE CONTROL（強化版）
# =========================================================
def detect_noise_penalty(text: str) -> float:
    noise_words = [
        "まとめ", "ランキング", "おすすめ",
        "wiki", "youtube", "amazon",
        "best", "top10",
        "人気", "比較", "レビュー"
    ]

    return min(sum(n in text for n in noise_words) * 0.2, 0.8)