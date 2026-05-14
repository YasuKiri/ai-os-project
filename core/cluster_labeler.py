from openai import OpenAI


# =========================================================
# ■ LLM CLUSTER LABELER（市場名生成）
# =========================================================
def label_cluster(client: OpenAI, posts: list) -> str:
    """
    複数投稿から「市場名（クラスタラベル）」を生成する
    """

    if not posts:
        return "unknown_market"

    # ---- テキスト圧縮（軽量化） ----
    sample_texts = []
    for p in posts[:5]:
        title = p.get("title", "")
        text = p.get("text", "")
        sample_texts.append(f"{title} {text}")

    joined = "\n".join(sample_texts)

    prompt = f"""
あなたはマーケットアナリストです。

以下の投稿群から「共通する市場テーマ」を1つだけ短く命名してください。

ルール:
- 3〜6単語
- 英語で簡潔に
- 抽象ではなく具体市場
- 例: "AI job automation tools", "SaaS pricing tools", "freelancer income tools"

投稿:
{joined}

出力は市場名だけ。
"""

    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a precise market analyst."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.2
        )

        label = res.choices[0].message.content.strip()

        return label

    except Exception as e:
        print("[CLUSTER LABEL ERROR]", e)
        return "unknown_market"