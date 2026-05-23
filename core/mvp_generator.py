import traceback
import json

from core.decision.roi_engine import compute_roi_score


# =========================================================
# ■ MVP GENERATION → REVENUE ENGINE VERSION
# =========================================================
def generate_mvp(client, debate_result, final_markets):

    if not final_markets and not debate_result:
        return build_default_mvp()

    # =====================================================
    # ■ 1. WINNER SELECTION
    # =====================================================
    winner = None

    try:
        if debate_result and debate_result.get("winner"):
            winner = debate_result["winner"]
    except:
        winner = None

    if not winner and final_markets:
        winner = final_markets[0].get("label", "unknown")

    # =====================================================
    # ■ 2. MARKET DATA BUILD
    # =====================================================
    market_data = final_markets[:3]

    debate_text = ""
    try:
        if debate_result:
            for a in debate_result.get("arguments", []):
                debate_text += f"\n{a.get('market')}: {a.get('argument')}"
    except:
        pass

    # =====================================================
    # ■ 3. STRUCTURED MVP PROMPT
    # =====================================================
    prompt = f"""
あなたはトップレベルのシリコンバレー創業者です。

以下の勝ち市場から「必ず収益化できるMVP」を設計してください。

# 勝ち市場
{winner}

# 市場データ
{json.dumps(market_data, ensure_ascii=False)}

# ディベート
{debate_text}

---

必ずJSONで出力してください：

{{
  "target_user": "",
  "pain": 0.0,
  "solution": "",
  "mvp": "",
  "features": ["", "", ""],
  "monetization": "",
  "first_customers": "",
  "why_now": "",
  "validation_24h": ""
}}
"""

    # =====================================================
    # ■ 4. LLM CALL
    # =====================================================
    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        raw = res.choices[0].message.content

    except Exception as e:
        print("[MVP GENERATION ERROR]", e)
        return build_default_mvp()

    # =====================================================
    # ■ 5. PARSE SAFE JSON
    # =====================================================
    try:
        parsed = json.loads(raw)
    except:
        parsed = {
            "raw": raw,
            "parse_error": True
        }

    # =====================================================
    # ■ 6. ROI ENRICHMENT（ここが重要）
    # =====================================================
    try:
        roi_input = {
            "pain": parsed.get("pain", 0.5),
            "money": 0.5,
            "urgency": 0.5,
            "competition": 0.5,
            "trend": 0.5,
            "execution_cost": 0.5
        }

        parsed["roi"] = compute_roi_score(roi_input)

    except Exception:
        traceback.print_exc()
        parsed["roi"] = {
            "roi_score": 0.5,
            "roi_level": "unknown",
            "reasons": []
        }

    # =====================================================
    # ■ 7. STRUCTURED OUTPUT WRAP
    # =====================================================
    return {
        "winner": winner,
        "mvp": parsed,
        "market_context": market_data
    }


# =========================================================
# ■ DEFAULT
# =========================================================
def build_default_mvp():

    return {
        "winner": "unknown",
        "mvp": {
            "target_user": "unknown",
            "pain": 0.5,
            "solution": "none",
            "mvp": "none",
            "features": [],
            "monetization": "none",
            "first_customers": "none",
            "why_now": "none",
            "validation_24h": "none",
            "roi": {
                "roi_score": 0.5,
                "roi_level": "unknown",
                "reasons": []
            }
        }
    }