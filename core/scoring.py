import json
import os
from typing import List, Dict, Any

# =========================================================
# ■ STORAGE
# =========================================================
WEIGHTS_PATH = "memory/scoring_weights.json"


# =========================================================
# ■ DEFAULT WEIGHTS（収益最適化型）
# =========================================================
def default_weights():
    return {
        "pain": 1.6,
        "money": 2.8,
        "urgency": 1.6,
        "friction": 1.3,
        "clarity": 1.4,
        "competition": 2.2,
        "engagement": 0.6
    }


# =========================================================
# ■ LOAD / SAVE
# =========================================================
def load_weights():
    if not os.path.exists(WEIGHTS_PATH):
        return default_weights()

    try:
        with open(WEIGHTS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)

        # 欠損補完（ここ重要：壊れ対策）
        base = default_weights()
        base.update(data)
        return base

    except:
        return default_weights()


def save_weights(weights):
    os.makedirs(os.path.dirname(WEIGHTS_PATH), exist_ok=True)

    with open(WEIGHTS_PATH, "w", encoding="utf-8") as f:
        json.dump(weights, f, ensure_ascii=False, indent=2)


# =========================================================
# ■ SAFE JSON PARSE
# =========================================================
def safe_json(text: str):
    try:
        return json.loads(text)
    except:
        return None


# =========================================================
# ■ FEATURE NORMALIZER（超重要）
# =========================================================
def normalize_features(f: Dict[str, Any]) -> Dict[str, float]:
    base = {
        "pain": 0.0,
        "money": 0.0,
        "urgency": 0.0,
        "friction": 0.0,
        "clarity": 0.0,
        "competition": 0.5,
        "engagement": 0.0
    }

    if not isinstance(f, dict):
        return base

    for k in base.keys():
        try:
            base[k] = float(f.get(k, base[k]))
        except:
            base[k] = 0.0

    return base


# =========================================================
# ■ LLM JUDGE（収益評価コア）
# =========================================================
def llm_judge(client, text: str):

    prompt = f"""
You are a strict venture capital analyst.

Evaluate monetization potential.

TEXT:
{text}

Return ONLY JSON:

{{
  "pain": 0-1,
  "money": 0-1,
  "urgency": 0-1,
  "friction": 0-1,
  "clarity": 0-1,
  "competition": 0-1
}}

Rules:
- be extremely strict
- if unclear → low scores
- focus on willingness to pay
"""

    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )

        parsed = safe_json(res.choices[0].message.content)

        if parsed:
            return normalize_features(parsed)

    except:
        pass

    return normalize_features({})


# =========================================================
# ■ SCORE ENGINE（収益最適化式）
# =========================================================
def compute_score(features: Dict[str, float], weights: Dict[str, float]):

    f = normalize_features(features)

    return (
        f["pain"] * weights["pain"] +
        f["money"] * weights["money"] +
        f["urgency"] * weights["urgency"] +
        f["friction"] * weights["friction"] +
        f["clarity"] * weights["clarity"] -
        f["competition"] * weights["competition"] +
        f["engagement"] * weights["engagement"]
    )


# =========================================================
# ■ MAIN SCORING PIPELINE
# =========================================================
def score_posts(
    posts: List[Dict[str, Any]],
    analyzed_results=None,
    text: str = "",
    diff: float = 1.0,
    client=None
):

    weights = load_weights()
    results = []

    for post in posts:

        if not isinstance(post, dict):
            continue

        raw_text = (
            post.get("text")
            or post.get("title")
            or ""
        )[:1500]

        features = llm_judge(client, raw_text) if client else normalize_features(
            post.get("features", {})
        )

        features = normalize_features(features)

        base_score = compute_score(features, weights)

        engagement = (
            float(post.get("upvotes", 0)) +
            float(post.get("comments", 0)) * 2
        ) * 0.01

        final_score = base_score + engagement

        results.append({
            "post": post,
            "text": raw_text,
            "features": features,
            "base_score": base_score,
            "final_score": final_score,
            "raw_posts": post.get("raw_posts", [post])
        })

    results.sort(key=lambda x: x["final_score"], reverse=True)

    return results


# =========================================================
# ■ LEARNING（安定収束型）
# =========================================================
def update_weights(results: List[Dict[str, Any]], success: bool, lr: float = 0.02):

    if not results:
        return

    weights = load_weights()

    top = results[:3]
    direction = 1 if success else -1

    for r in top:
        f = normalize_features(r.get("features", {}))

        for k in weights.keys():
            weights[k] += lr * f[k] * direction

    # 安定化（収益AIはここが重要）
    for k in weights:
        weights[k] = max(0.1, min(8.0, weights[k]))

    save_weights(weights)


# =========================================================
# ■ INSIGHT（収益ドライバー）
# =========================================================
def explain_top_factors():

    weights = load_weights()
    sorted_w = sorted(weights.items(), key=lambda x: x[1], reverse=True)

    return {
        "top_revenue_drivers": sorted_w[:3],
        "weak_factors": sorted_w[-2:]
    }