from typing import List, Dict, Any


# =========================================================
# ■ MEANING-BASED RANKING ENGINE（完成版）
# =========================================================
def rank_posts_by_meaning(
    posts: List[Dict[str, Any]],
    diff: float = 1.0
) -> List[Dict[str, Any]]:

    ranked = []

    for p in posts:
        text = (p.get("text") or "").lower()

        pain = p.get("pain", 0.0)
        money = p.get("money", 0.0)
        urgency = p.get("urgency", 0.0)

        # =====================================================
        # ■ 意味構造（拡張）
        # =====================================================
        semantic = {
            "problem_clarity": detect_clarity(text),
            "solution_gap": detect_gap(text),
            "intent_strength": detect_intent(text),
            "monetizable": detect_monetization(text),
            "concreteness": detect_concreteness(text),
            "noise_penalty": detect_noise_penalty(text)
        }

        # =====================================================
        # ■ 意味スコア（コアロジック）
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
        # ■ 相互作用（ここが重要）
        # =====================================================
        synergy = (
            (pain * semantic["intent_strength"]) * 0.4 +
            (money * semantic["monetizable"]) * 0.4
        )

        raw_score = base_score + synergy

        # =====================================================
        # ■ ノイズ減衰
        # =====================================================
        final_score = (raw_score * diff) * (1 - semantic["noise_penalty"])

        p["semantic"] = semantic
        p["final_score"] = round(final_score, 4)

        ranked.append(p)

    return sorted(ranked, key=lambda x: x["final_score"], reverse=True)


# =========================================================
# ■ 意味抽出ルール（改善版）
# =========================================================
def detect_clarity(text: str) -> float:
    keywords = ["困っている", "悩み", "問題", "課題", "できない"]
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


# =========================================================
# ■ 新規：具体性スコア（重要）
# =========================================================
def detect_concreteness(text: str) -> float:
    keywords = ["方法", "手順", "やり方", "ステップ", "具体的"]
    return min(sum(k in text for k in keywords) * 0.2, 1.0)


# =========================================================
# ■ 新規：ノイズペナルティ
# =========================================================
def detect_noise_penalty(text: str) -> float:
    noise_words = [
        "まとめ", "ランキング", "おすすめ",
        "top10", "best", "wiki", "youtube", "amazon"
    ]

    return min(sum(n in text for n in noise_words) * 0.2, 0.8)