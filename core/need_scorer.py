from typing import List, Dict, Any


# =========================================================
# ■ LIGHT FEATURE ENGINE（収益拡張版）
# =========================================================
def extract_features(text: str):

    t = text.lower()

    pain_words = [
        "problem", "issue", "struggle", "pain", "difficult",
        "困った", "できない", "悩み", "エラー"
    ]

    money_words = [
        "pay", "revenue", "money", "sales", "cost",
        "有料", "課金", "収益", "売上"
    ]

    urgency_words = [
        "urgent", "now", "asap", "immediately",
        "今すぐ", "急ぎ", "至急"
    ]

    friction_words = [
        "manual", "time", "repetitive", "annoying",
        "手作業", "時間がかかる", "面倒"
    ]

    engagement_words = [
        "how", "why", "help", "need", "looking",
        "助けて", "欲しい", "探している"
    ]

    willingness_words = [
        "subscribe", "buy", "purchase", "fee",
        "払う", "購入", "課金", "サブスク"
    ]

    frequency_words = [
        "daily", "everyday", "often", "always",
        "毎日", "頻繁", "いつも"
    ]

    market_fit_words = [
        "scale", "market", "b2b", "automation",
        "市場", "ビジネス", "自動化", "拡張"
    ]

    def score(words):
        # 安定版スコア（暴走防止＋ノイズ耐性）
        hits = sum(1 for w in words if w in t)
        return min(hits * 0.3, 1.0)

    return {
        "pain": score(pain_words),
        "money": score(money_words),
        "urgency": score(urgency_words),
        "friction": score(friction_words),
        "engagement": score(engagement_words),

        "willingness_to_pay": score(willingness_words),
        "frequency": score(frequency_words),
        "market_fit": score(market_fit_words),
    }


# =========================================================
# ■ MAIN SCORER（安定化＋収益最適化）
# =========================================================
def score_posts(
    posts: List[Dict[str, Any]],
    client=None,   # ★互換用（未使用・削除しない）
    analyzed_results=None,
    query: str = "",
    diff: float = 1.0
) -> List[Dict[str, Any]]:

    scored = []

    for post in posts:

        if not isinstance(post, dict):
            continue

        text = str(
            post.get("text")
            or post.get("title")
            or ""
        )

        if not text:
            continue

        features = extract_features(text)

        numeric_engagement = (
            float(post.get("upvotes", 0)) +
            float(post.get("comments", 0)) * 2
        ) * 0.01

        # =====================================================
        # ■ BASE SCORE（収益圧力モデル）
        # =====================================================
        base_score = (
            features["pain"] * 2.5 +
            features["money"] * 3.0 +
            features["urgency"] * 2.0 +
            features["friction"] * 1.5 +
            features["engagement"] * 1.0 +

            features["willingness_to_pay"] * 4.0 +
            features["frequency"] * 2.5 +
            features["market_fit"] * 3.5 +

            numeric_engagement
        )

        # 安定化（負スコア防止）
        base_score = max(base_score, 0.0)

        # diff補正（市場圧力反映）
        final_score = base_score * (1 + diff * 0.1)

        scored.append({
            "text": text,
            "features": features,
            "base_score": base_score,
            "final_score": final_score,
            "cluster": post.get("cluster", "unknown"),
            "raw_posts": [post]
        })

    # ★安全ガード
    if len(scored) == 0:
        return []

    # ソート（収益ランキング）
    scored.sort(key=lambda x: x["final_score"], reverse=True)

    return scored


# =========================================================
# ■ DEBUG TOOL（Telegram表示にも使える）
# =========================================================
def explain_features(sample: Dict[str, Any]):

    f = sample.get("features", {})

    if not f:
        return {
            "top_signal": None,
            "features": {}
        }

    return {
        "top_signal": max(f.items(), key=lambda x: x[1]),
        "features": f
    }