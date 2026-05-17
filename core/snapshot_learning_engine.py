from typing import List, Dict, Any
import os
import json
from collections import Counter
import re


# =========================================================
# ■ CONFIG
# =========================================================
MIN_SUCCESS_MARKET_SCORE = 0.45


# =========================================================
# ■ SNAPSHOT LOADER
# =========================================================
def load_snapshots(path="logs/snapshots") -> List[Dict[str, Any]]:
    snapshots = []

    if not os.path.exists(path):
        return snapshots

    for file in os.listdir(path):
        if not file.endswith(".json"):
            continue

        try:
            with open(os.path.join(path, file), "r", encoding="utf-8") as f:
                snapshots.append(json.load(f))
        except:
            continue

    return snapshots


# =========================================================
# ■ SUCCESS MARKET EXTRACTION（強化版）
# =========================================================
def extract_success_snapshots(snapshots: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    results = []

    for s in snapshots:

        evaluation = s.get("evaluation")
        market_score = s.get("market_score", 0)

        # dict対応
        if isinstance(evaluation, dict):
            evaluation = evaluation.get("result", "")

        is_success = (
            s.get("is_success_market") is True
            or (evaluation == "success" and market_score >= MIN_SUCCESS_MARKET_SCORE)
        )

        if is_success:
            results.append(s)

    return results


# =========================================================
# ■ TEXT NORMALIZATION
# =========================================================
def normalize_keywords(text: str) -> List[str]:
    if not text:
        return []

    # 記号除去
    text = re.sub(r"[^a-zA-Z0-9ぁ-んァ-ン一-龥 ]", " ", text)

    words = text.lower().split()

    # ノイズ除去
    stop_words = {
        "the", "is", "a", "to", "of", "and",
        "で", "は", "が", "を", "に", "の"
    }

    return [w for w in words if len(w) > 2 and w not in stop_words]


# =========================================================
# ■ PATTERN MINING（強化版）
# =========================================================
def analyze_success_patterns(success_snaps: List[Dict[str, Any]]) -> Dict[str, Any]:

    all_keywords = []
    pain_scores = []
    money_scores = []

    for snap in success_snaps:

        meaning = snap.get("meaning", {}) or {}
        user_text = snap.get("user_text", "")

        keywords = normalize_keywords(user_text)
        all_keywords.extend(keywords)

        pain_scores.append(meaning.get("pain_level", 0))
        money_scores.append(meaning.get("money_potential", 0))

    # 頻出ワード（上位）
    keyword_freq = Counter(all_keywords).most_common(15)

    return {
        "top_keywords": keyword_freq,
        "avg_pain": sum(pain_scores) / len(pain_scores) if pain_scores else 0,
        "avg_money": sum(money_scores) / len(money_scores) if money_scores else 0,
        "sample_size": len(success_snaps)
    }


# =========================================================
# ■ QUERY OPTIMIZER（コア改善）
# =========================================================
def optimize_search_query(base_query: str, patterns: Dict[str, Any]) -> str:

    keywords = [k for k, _ in patterns.get("top_keywords", [])]

    # 上位キーワードを重み付きで注入
    boost_terms = " ".join(keywords[:7])

    # 安定ワード（市場抽出精度維持）
    base_boost = "悩み 困る 解決 方法 できない 時間ない"

    return f"{base_query} {boost_terms} {base_boost}".strip()


# =========================================================
# ■ FULL PIPELINE
# =========================================================
def build_improved_market_engine_query(query: str) -> Dict[str, Any]:

    snapshots = load_snapshots()
    success = extract_success_snapshots(snapshots)

    patterns = analyze_success_patterns(success)

    improved_query = optimize_search_query(query, patterns)

    return {
        "original_query": query,
        "improved_query": improved_query,
        "patterns": patterns,
        "success_sample_size": len(success)
    }