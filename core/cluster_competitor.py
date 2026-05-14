def compare_clusters(client, ranked_clusters):
    """
    cluster同士を比較して勝ち市場を出す
    """

    if not ranked_clusters:
        return []

    enriched = []

    # =====================================================
    # ■ ① 各クラスタをLLMで要約
    # =====================================================
    for c in ranked_clusters:

        label = c.get("label", c.get("cluster"))
        posts = c.get("raw_posts", [])

        sample_text = "\n".join([
            p.get("title", "") + " " + p.get("text", "")
            for p in posts[:5]
        ])

        prompt = f"""
あなたはマーケットアナリストです。

以下の市場を評価してください。

市場名:
{label}

投稿内容:
{sample_text}

以下を0〜1で出力してください:

- pain（問題の強さ）
- money（収益化のしやすさ）
- growth（成長性）

最後に総合スコアも出す。

出力形式:
pain: x
money: x
growth: x
score: x
"""

        try:
            res = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            )

            text = res.choices[0].message.content

            # =================================================
            # ■ ② パース（簡易）
            # =================================================
            values = {
                "pain": 0.5,
                "money": 0.5,
                "growth": 0.5,
                "score": c.get("score", 0.0)
            }

            for line in text.split("\n"):
                if ":" in line:
                    k, v = line.split(":")
                    k = k.strip()
                    try:
                        values[k] = float(v.strip())
                    except:
                        pass

            enriched.append({
                "label": label,
                "base_score": c.get("score", 0),
                "pain": values["pain"],
                "money": values["money"],
                "growth": values["growth"],
                "final_score": (
                    values["pain"] * 0.4 +
                    values["money"] * 0.4 +
                    values["growth"] * 0.2
                ),
                "raw": c
            })

        except Exception as e:
            print("[CLUSTER COMPARE ERROR]", e)

    # =====================================================
    # ■ ③ ランキング
    # =====================================================
    enriched.sort(key=lambda x: x["final_score"], reverse=True)

    return enriched