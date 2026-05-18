import json
import re


# =========================================================
# ■ SUCCESS / FAILURE + SCORE JUDGE
# =========================================================
def judge_success(client, user_text: str, reply: str) -> str:
    """
    軽量ルールベース判定（保険用）
    → 学習のベースラベル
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
        "error",
        "cannot",
        "failed"
    ]

    for kw in failure_keywords:
        if kw.lower() in reply_lower:
            return "failure"

    if len(reply) < 20:
        return "failure"

    # 意味接続チェック
    overlap = 0
    for word in re.findall(r"\w+", user_lower):
        if len(word) >= 2 and word in reply_lower:
            overlap += 1

    if overlap == 0 and len(user_text) > 8:
        return "failure"

    return "success"


# =========================================================
# ■ SUCCESS SCORE（★追加：学習用コア）
# =========================================================
def compute_success_score(user_text: str, reply: str) -> float:
    """
    0.0〜1.0の連続スコア
    → これが学習の“燃料”
    """

    if not reply:
        return 0.0

    score = 0.5  # baseline

    # 長さ（情報量）
    if len(reply) > 50:
        score += 0.15
    if len(reply) > 150:
        score += 0.1

    # キーワード否定
    failure_keywords = ["エラー", "失敗", "error", "cannot"]
    if any(k.lower() in reply.lower() for k in failure_keywords):
        score -= 0.4

    # 意味一致
    user_words = set(re.findall(r"\w+", user_text.lower()))
    reply_words = set(re.findall(r"\w+", reply.lower()))

    overlap = len(user_words & reply_words)

    if overlap > 0:
        score += min(0.3, overlap * 0.05)
    else:
        score -= 0.2

    # clamp
    return max(0.0, min(1.0, score))


# =========================================================
# ■ SAFE JSON PARSE
# =========================================================
def safe_json_parse(content: str):
    """
    壊れたJSON対策
    """

    if not content:
        return None

    try:
        return json.loads(content)
    except:
        pass

    try:
        start = content.find("{")
        end = content.rfind("}") + 1
        if start != -1 and end != -1:
            return json.loads(content[start:end])
    except:
        return None

    return None


# =========================================================
# ■ MEANING ANALYSIS（市場価値抽出）
# =========================================================
def analyze_meaning(client, user_text: str, reply: str):
    """
    ビジネス価値・市場圧力の抽出
    """

    try:
        prompt = f"""
You are a startup market analyst.

Analyze this interaction:

User:
{user_text}

AI:
{reply}

Return ONLY valid JSON:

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
            messages=[{"role": "user", "content": prompt}],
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


# =========================================================
# ■ FULL EVALUATION WRAPPER（★追加：学習接続用）
# =========================================================
def evaluate_interaction(client, user_text: str, reply: str):
    """
    学習用の統一出力
    """

    label = judge_success(client, user_text, reply)
    score = compute_success_score(user_text, reply)
    meaning = analyze_meaning(client, user_text, reply)

    return {
        "label": label,        # success/failure
        "score": score,        # 0.0〜1.0（学習用）
        "meaning": meaning     # 市場特徴量
    }