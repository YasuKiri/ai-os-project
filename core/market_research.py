from typing import List, Dict, Any
from ddgs import DDGS
import re

# ★学習エンジン接続
try:
    from core.snapshot_learning_engine import build_improved_market_engine_query
    LEARNING_ENABLED = True
except:
    LEARNING_ENABLED = False


# =========================================================
# ■ NOISE KEYWORDS
# =========================================================
BLOCK_WORDS = [
    "dog",
    "犬",
    "pet",
    "psych",
    "psychology",
    "national geographic",
    "wikipedia",
    "youtube",
    "amazon",
    "楽天",
    "wiki"
]


# =========================================================
# ■ CORE MARKET DATA ENGINE
# =========================================================
def fetch_market_posts(query: str) -> List[Dict[str, Any]]:

    if not query:
        return []

    normalized = normalize_query(query)

    # =====================================================
    # ■ 学習クエリ生成（安全化レイヤー付き）
    # =====================================================
    search_query = build_search_query(normalized)

    if LEARNING_ENABLED:
        try:
            learned = build_improved_market_engine_query(normalized)

            improved = learned.get("improved_query", "")

            # ★安全チェック（空・異常対策）
            if isinstance(improved, str) and len(improved.strip()) > 3:
                search_query = improved

        except Exception:
            # 学習失敗でも必ずフォールバック
            search_query = build_search_query(normalized)

    results = []

    try:
        with DDGS() as ddgs:
            raw = list(ddgs.text(search_query, max_results=10))

        for item in raw:
            title = item.get("title", "")
            body = item.get("body", "")
            href = item.get("href", "")

            text = f"{title} {body}".strip()

            if not text:
                continue

            # =================================================
            # ■ ノイズ除去
            # =================================================
            if is_noise(text):
                continue

            if len(text) < 60:
                continue

            # =================================================
            # ■ スコアリング（安定化）
            # =================================================
            pain = detect_pain(text)
            money = detect_money(text)
            urgency = detect_urgency(text)

            market_score = (
                pain * 0.45 +
                money * 0.35 +
                urgency * 0.2
            )

            # ★防御：NaN / None / 負値対策
            if not isinstance(market_score, (int, float)):
                market_score = 0.0

            market_score = max(0.0, min(float(market_score), 1.0))

            # 弱市場除外
            if market_score < 0.30:
                continue

            results.append({
                "title": title or normalized,
                "text": text,

                "upvotes": 0,
                "comments": 0,

                "pain": pain,
                "money": money,
                "urgency": urgency,
                "trend": 0.6,

                "market_score": round(market_score, 3),
                "source": href or "ddgs"
            })

        # ★安定ソート
        return sorted(results, key=lambda x: x.get("market_score", 0), reverse=True)

    except Exception as e:
        print(f"[MARKET_RESEARCH_ERROR] {e}")

    # =====================================================
    # ■ fallback
    # =====================================================
    return [
        {
            "title": f"[fallback] {query}",
            "text": f"{query} needs validation",

            "pain": 0.4,
            "money": 0.4,
            "urgency": 0.4,
            "trend": 0.4,

            "market_score": 0.4,
            "source": "fallback"
        }
    ]


# =========================================================
# ■ SEARCH QUERY BUILDER
# =========================================================
def build_search_query(query: str) -> str:

    if any(word in query for word in ["副業", "稼ぎたい", "収入", "お金"]):
        return f"{query} 悩み 解決できない 困っている 時間がない 稼げない 不安"
    else:
        return f"{query} problem pain frustration difficulty barrier"


# =========================================================
# ■ NOISE FILTER
# =========================================================
def is_noise(text: str) -> bool:
    lower = text.lower()

    for word in BLOCK_WORDS:
        if word in lower:
            return True

    if "advertisement" in lower:
        return True

    return False


# =========================================================
# ■ SIGNAL DETECTORS
# =========================================================
def detect_pain(text: str) -> float:
    keywords = ["悩み", "困る", "苦しい", "不安", "面倒", "つらい",
                "pain", "problem", "frustration", "difficulty"]

    return min(sum(k in text.lower() for k in keywords) * 0.25, 1.0)


def detect_money(text: str) -> float:
    keywords = ["稼ぐ", "副業", "収入", "お金", "収益",
                "money", "income", "profit", "earn"]

    return min(sum(k in text.lower() for k in keywords) * 0.25, 1.0)


def detect_urgency(text: str) -> float:
    keywords = ["今すぐ", "急ぎ", "至急", "すぐ",
                "urgent", "now", "immediately", "quick"]

    return min(sum(k in text.lower() for k in keywords) * 0.25, 1.0)


# =========================================================
# ■ QUERY NORMALIZATION
# =========================================================
def normalize_query(query: str) -> str:
    return query.strip().lower() if query else ""


def extract_keywords(query: str) -> List[str]:
    if not query:
        return []
    return [q for q in query.replace(",", " ").split() if q]


# =========================================================
# ■ MARKET SIGNAL ENGINE
# =========================================================
def enrich_market_signal(query: str) -> Dict[str, Any]:
    keywords = extract_keywords(query)

    return {
        "query": query,
        "keywords": keywords,
        "signal_strength": min(len(keywords) * 0.2, 1.0),
        "market_stage": "real_problem_discovery",
        "monetization_potential": 0.65
    }


# =========================================================
# ■ SAFE WRAPPER
# =========================================================
def safe_market_wrapper(query: str) -> Dict[str, Any]:
    posts = fetch_market_posts(query)
    signal = enrich_market_signal(query)

    return {
        "posts": posts,
        "signal": signal
    }