def run_market_debate(client, clusters):
    """
    AI同士で市場を議論させて勝ち市場を決める
    """

    if not clusters:
        return None

    # =====================================================
    # ■ ① 各市場の主張生成（Debate）
    # =====================================================
    arguments = []

    for c in clusters[:5]:

        label = c.get("label", "unknown")
        posts = c.get("raw_posts", [])

        sample = "\n".join([
            p.get("title", "") + " " + p.get("text", "")
            for p in posts[:3]
        ])

        prompt = f"""
あなたはスタートアップ創業者です。
この市場が「最も儲かる」と主張してください。

市場: {label}

データ:
{sample}

以下を必ず含めて主張:
- なぜ痛みが強いか
- なぜお金になるか
- なぜ今タイミングが良いか
"""

        try:
            res = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )

            arguments.append({
                "market": label,
                "argument": res.choices[0].message.content
            })

        except Exception as e:
            print("[DEBATE ARG ERROR]", e)

    # =====================================================
    # ■ ② 審判AI（Judge）
    # =====================================================
    judge_prompt = "以下の市場主張を比較し、最も勝つ市場を1つ選べ。\n\n"

    for a in arguments:
        judge_prompt += f"""
市場: {a['market']}
主張:
{a['argument']}
----------------------
"""

    judge_prompt += "\n勝者の市場名だけを1つ出力してください。"

    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": judge_prompt}],
            temperature=0.2
        )

        winner = res.choices[0].message.content.strip()

    except Exception as e:
        print("[DEBATE JUDGE ERROR]", e)
        winner = None

    return {
        "winner": winner,
        "arguments": arguments
    }