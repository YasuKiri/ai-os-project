from typing import List, Dict, Any
from ddgs import DDGS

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
        return fallback_posts("empty query")

    normalized = normalize_query(query)
    search_query = build_search_query(normalized)

    # =====================================================
    # ■ 学習クエリ生成（安全化）
    # =====================================================
    if LEARNING_ENABLED:
        try:
            learned = build_improved_market_engine_query(normalized)
            improved = learned.get("improved_query", "")

            if isinstance(improved, str) and len(improved.strip()) > 3:
                search_query = improved

        except Exception:
            pass

    results = []

    try:
        with DDGS() as ddgs:
            raw = list(ddgs.text(search_query, max_results=10))

        for item in raw:
            title = str(item.get("title", ""))
            body = str(item.get("body", ""))
            href = str(item.get("href", ""))

            text = f"{title} {body}".strip()

            if not text:
                continue

            # ノイズ除去
            if is_noise(text):
                continue

            # 短文でも許可（以前より緩和）
            if len(text) < 20:
                continue

            pain = detect_pain(text)
            money = detect_money(text)
            urgency = detect_urgency(text)

            # ★最低値補正（0件防止）
            pain = max(pain, 0.35)
            money = max(money, 0.35)
            urgency = max(urgency, 0.25)

            market_score = (
                pain * 0.45 +
                money * 0.35 +
                urgency * 0.20
            )

            market_score = max(0.0, min(float(market_score), 1.0))

            results.append({
                "title": title or normalized,
                "text": text,
                "upvotes": 0,
                "comments": 0,
                "pain": pain,
                "money": money,
                "urgency": urgency,
                "clarity": 0.6,
                "competition": 0.5,
                "execution_cost": 0.4,
                "trend": 0.6,
                "market_score": round(market_score, 3),
                "source": href or "ddgs"
            })

        # ★検索結果ゼロなら fallback
        if not results:
            return fallback_posts(query)

        return sorted(results, key=lambda x: x.get("market_score", 0), reverse=True)

    except Exception as e:
        print(f"[MARKET_RESEARCH_ERROR] {e}")
        return fallback_posts(query)


# =========================================================
# ■ FALLBACK
# =========================================================
def fallback_posts(query: str) -> List[Dict[str, Any]]:
    return [
        {
            "title": f"[fallback] {query}",
            "text": f"{query} needs validation",
            "upvotes": 0,
            "comments": 0,
            "pain": 0.5,
            "money": 0.5,
            "urgency": 0.5,
            "clarity": 0.5,
            "competition": 0.5,
            "execution_cost": 0.5,
            "trend": 0.5,
            "market_score": 0.5,
            "source": "fallback"
        }
    ]


# =========================================================
# ■ SEARCH QUERY BUILDER
# =========================================================
def build_search_query(query: str) -> str:

    if any(word in query for word in ["副業", "稼ぎたい", "収入", "お金"]):
        return f"{query} 悩み 副業 課題 困っている 不安"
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
    keywords = [
        "悩み", "困る", "苦しい", "不安", "面倒", "つらい",
        "pain", "problem", "frustration", "difficulty"
    ]

    return min(sum(k in text.lower() for k in keywords) * 0.25, 1.0)


def detect_money(text: str) -> float:
    keywords = [
        "稼ぐ", "副業", "収入", "お金", "収益",
        "money", "income", "profit", "earn"
    ]

    return min(sum(k in text.lower() for k in keywords) * 0.25, 1.0)


def detect_urgency(text: str) -> float:
    keywords = [
        "今すぐ", "急ぎ", "至急", "すぐ",
        "urgent", "now", "immediately", "quick"
    ]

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