from collections import defaultdict
import math
from openai import OpenAI


# =========================================================
# ■ MEANING RELATEDNESS (LLM-FREE LIGHT VERSION)
# =========================================================
def is_related(user_text: str, post_text: str) -> bool:
    """
    軽量意味判定（完全LLM化すると遅いのでハイブリッド）
    """

    user_text = user_text.lower()
    post_text = post_text.lower()

    # 最低限のシグナル
    strong_signals = [
        "ai", "ビジネス", "稼ぐ", "money", "startup",
        "market", "automation", "tool"
    ]

    if any(s in user_text for s in strong_signals):
        return True

    # キーワード重なり
    user_words = set(user_text.split())
    post_words = set(post_text.split())

    overlap = user_words & post_words

    return len(overlap) >= 1


# =========================================================
# ■ SCORE POSTS (MEANING-BASED VERSION)
# =========================================================
def score_posts(posts, analyzed_results=None, user_text=""):
    if analyzed_results is None:
        analyzed_results = []

    clusters = defaultdict(list)

    # =====================================================
    # ① FILTER (意味ベース)
    # =====================================================
    filtered = []

    for p in posts:
        text = p.get("title", "") + " " + p.get("text", "")

        if user_text and not is_related(user_text, text):
            continue

        filtered.append(p)

    if not filtered:
        filtered = posts[:10]

    # =====================================================
    # ② CLUSTER (簡易グルーピング)
    # =====================================================
    for p in filtered:
        text = p.get("title", "") + " " + p.get("text", "")

        key = " ".join(text.lower().split()[:3])  # 仮キー

        clusters[key].append(p)

    scored = []

    # =====================================================
    # ③ SCORE (意味スコア)
    # =====================================================
    for key, items in clusters.items():

        frequency = len(items)

        # 出現頻度ベース
        base_score = 1 - math.exp(-frequency * 0.35)

        # デフォルト感情スコア
        pain = 0.5
        money = 0.5
        urgency = 0.5

        # analyze結果があれば使う
        if analyzed_results:
            pain = sum(a.get("meaning", {}).get("pain_level", 0.5)
                       for a in analyzed_results) / len(analyzed_results)

            money = sum(a.get("meaning", {}).get("money_potential", 0.5)
                        for a in analyzed_results) / len(analyzed_results)

            urgency = sum(a.get("meaning", {}).get("urgency", 0.5)
                          for a in analyzed_results) / len(analyzed_results)

        # =================================================
        # ■ MEANING SCORE CORE
        # =================================================
        score = base_score * (
            (pain ** 1.4) * 0.5 +
            (money ** 1.3) * 0.3 +
            (urgency ** 1.6) * 0.2
        )

        scored.append({
            "cluster": key,
            "score": round(score, 4),
            "frequency": frequency,
            "pain": round(pain, 3),
            "money": round(money, 3),
            "urgency": round(urgency, 3),
            "raw_posts": items
        })

    scored.sort(key=lambda x: x["score"], reverse=True)

    return scored