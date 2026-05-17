from typing import List, Dict, Any


# =========================================================
# ■ HARD FILTER（完全除外）
# =========================================================
BLOCK_PATTERNS = [
    "wikipedia",
    "youtube",
    "amazon",
    "news",
    "definition",
    "what is",
    "とは",
    "意味",
    "解説",
    "まとめ"
]


def is_bad_market(text: str) -> bool:
    t = text.lower()

    for b in BLOCK_PATTERNS:
        if b in t:
            return True

    # 短すぎる情報
    if len(text) < 60:
        return True

    return False


# =========================================================
# ■ SCORE BOOSTER（収益偏重）
# =========================================================
def boost_score(item: Dict[str, Any]) -> float:
    pain = item.get("pain", 0)
    money = item.get("money", 0)
    urgency = item.get("urgency", 0)

    # ★重要：money最優先設計
    return (
        money * 0.5 +
        pain * 0.3 +
        urgency * 0.2
    )


# =========================================================
# ■ MAIN CLEANER
# =========================================================
def clean_rankings(ranked: List[Dict[str, Any]]) -> List[Dict[str, Any]]:

    if not ranked:
        return []

    cleaned = []

    for r in ranked:

        text = r.get("text", "")

        # ① ハード除外
        if is_bad_market(text):
            continue

        # ② スコア再計算（上書き）
        new_score = boost_score(r)

        r["clean_score"] = round(new_score, 4)

        # ③ 最低ライン
        if new_score < 0.25:
            continue

        cleaned.append(r)

    # ④ 再ランキング（重要）
    cleaned.sort(key=lambda x: x["clean_score"], reverse=True)

    return cleaned