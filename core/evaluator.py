import json


# =========================================================
# ■ SUCCESS / FAILURE JUDGE
# =========================================================
def judge_success(client, user_text: str, reply: str) -> str:
    """
    軽量判定 + 意味一致確認
    """

    if not reply:
        return "failure"

    reply_lower = reply.lower()
    user_lower = user_text.lower()

    failure_keywords = [
        "エラー",
        "失敗",
        "わかりません",
        "現在システム",
        "error"
    ]

    for kw in failure_keywords:
        if kw.lower() in reply_lower:
            return "failure"

    if len(reply) < 20:
        return "failure"

    # 質問との意味接続が弱すぎる場合
    overlap = 0
    for word in user_lower.split():
        if len(word) >= 2 and word in reply_lower:
            overlap += 1

    if overlap == 0 and len(user_text) > 8:
        return "failure"

    return "success"


# =========================================================
# ■ SAFE JSON
# =========================================================
def safe_json_parse(content: str):
    try:
        return json.loads(content)
    except:
        pass

    try:
        start = content.find("{")
        end = content.rfind("}") + 1
        return json.loads(content[start:end])
    except:
        return None


# =========================================================
# ■ MEANING ANALYSIS
# =========================================================
def analyze_meaning(client, user_text: str, reply: str):
    """
    市場価値抽出
    """

    try:
        prompt = f"""
You are a market analyst.

Analyze the following interaction.

User:
{user_text}

AI:
{reply}

Return ONLY valid JSON.

{{
  "pain_level": 0.0,
  "money_potential": 0.0,
  "urgency": 0.0,
  "category": "string",
  "reason": "string"
}}
"""

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0
        )

        content = response.choices[0].message.content
        parsed = safe_json_parse(content)

        if parsed:
            return parsed

    except Exception as e:
        return {
            "pain_level": 0.5,
            "money_potential": 0.5,
            "urgency": 0.5,
            "category": "error",
            "reason": str(e)
        }

    return {
        "pain_level": 0.5,
        "money_potential": 0.5,
        "urgency": 0.5,
        "category": "unknown",
        "reason": "parse_error"
    }