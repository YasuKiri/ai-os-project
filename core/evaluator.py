import json


# =========================================================
# ■ SUCCESS / FAILURE JUDGE
# =========================================================
def judge_success(client, user_text: str, reply: str) -> str:
    """
    超軽量ルールベース判定（安定性優先）
    """

    if not reply:
        return "failure"

    # 明らかな失敗パターン
    failure_keywords = [
        "エラー",
        "失敗",
        "わかりません",
        "現在システム",
        "error"
    ]

    for kw in failure_keywords:
        if kw in reply.lower():
            return "failure"

    # 短すぎる回答は失敗扱い
    if len(reply) < 10:
        return "failure"

    return "success"


# =========================================================
# ■ MEANING ANALYSIS (OS CORE)
# =========================================================
def analyze_meaning(client, user_text: str, reply: str):
    """
    市場価値抽出（pain / money / urgency）
    """

    try:
        prompt = f"""
You are a market analyst.

Extract structured signals from this conversation.

User:
{user_text}

AI:
{reply}

Return ONLY JSON:

{{
  "pain_level": 0.0-1.0,
  "money_potential": 0.0-1.0,
  "urgency": 0.0-1.0,
  "category": "string",
  "reason": "short explanation"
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

        # JSON安全パース
        try:
            return json.loads(content)
        except:
            # フォールバック
            return {
                "pain_level": 0.5,
                "money_potential": 0.5,
                "urgency": 0.5,
                "category": "unknown",
                "reason": "parse_error"
            }

    except Exception as e:
        return {
            "pain_level": 0.5,
            "money_potential": 0.5,
            "urgency": 0.5,
            "category": "error",
            "reason": str(e)
        }