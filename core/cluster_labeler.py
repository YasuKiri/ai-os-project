from typing import List, Dict, Any
import re


# =========================================================
# ■ RULE-BASED FALLBACK LABELER
# =========================================================
def rule_based_label(posts: List[str]) -> str:

    text = " ".join(posts).lower()

    rules = [
        ("AI automation", ["automation", "workflow", "自動化"]),
        ("Customer support", ["support", "help", "問い合わせ"]),
        ("Invoice / Finance", ["invoice", "payment", "請求", "支払い"]),
        ("Content creation", ["content", "video", "writing", "記事"]),
        ("Developer tools", ["api", "code", "bug", "error"])
    ]

    for label, keywords in rules:
        if any(k in text for k in keywords):
            return label

    return "General market"


# =========================================================
# ■ MAIN LLM LABELER (SAFE WRAPPER)
# =========================================================
def label_cluster(client, raw_posts: List[Dict[str, Any]]) -> str:

    try:
        texts = [
            p.get("text", "") if isinstance(p, dict) else str(p)
            for p in raw_posts
        ]

        prompt = f"""
You are a market analyst.

Cluster these posts into ONE clear business market name.

Rules:
- must be specific
- must describe buyer pain
- max 8 words

Posts:
{texts[:10]}
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a strict market labeling AI."},
                {"role": "user", "content": prompt}
            ],
            timeout=10
        )

        label = response.choices[0].message.content.strip()

        if not label:
            raise ValueError("Empty label")

        return label

    except Exception as e:
        print("[CLUSTER LABEL FALLBACK]", e)

        # =====================================================
        # ■ FALLBACK LAYER
        # =====================================================
        try:
            return rule_based_label(
                [p.get("text", "") for p in raw_posts]
            )
        except Exception:
            return "Unknown market"