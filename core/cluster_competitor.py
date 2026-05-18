from typing import List, Dict, Any


def compare_clusters(client, ranked_clusters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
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

        try:
            label = c.get("label", c.get("cluster", "unknown"))
            posts = c.get("raw_posts", [])

            sample_text = "\n".join([
                f'{p.get("title", "")} {p.get("text", "")}'
                for p in posts[:5]
                if isinstance(p, dict)
            ])

            # 空投稿対策
            if not sample_text.strip():
                sample_text = "No market posts"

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

            res = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            )

            text = res.choices[0].message.content or ""

            # =================================================
            # ■ ② パース（安全版）
            # =================================================
            values = {
                "pain": 0.5,
                "money": 0.5,
                "growth": 0.5,
                "score": float(c.get("score", 0.0))
            }

            for line in text.split("\n"):
                if ":" not in line:
                    continue

                parts = line.split(":", 1)
                if len(parts) != 2:
                    continue

                k = parts[0].strip().lower()
                v = parts[1].strip()

                try:
                    values[k] = float(v)
                except:
                    pass

            final_score = (
                values["pain"] * 0.4 +
                values["money"] * 0.4 +
                values["growth"] * 0.2
            )

            enriched.append({
                "label": label,
                "base_score": float(c.get("score", 0)),
                "pain": values["pain"],
                "money": values["money"],
                "growth": values["growth"],
                "final_score": round(final_score, 4),
                "raw": c
            })

        except Exception as e:
            print("[CLUSTER COMPARE ERROR]", e)

            # fallback追加
            enriched.append({
                "label": c.get("label", "unknown"),
                "base_score": float(c.get("score", 0)),
                "pain": 0.5,
                "money": 0.5,
                "growth": 0.5,
                "final_score": float(c.get("score", 0)),
                "raw": c
            })

    # =====================================================
    # ■ ③ ランキング
    # =====================================================
    enriched.sort(
        key=lambda x: x.get("final_score", 0),
        reverse=True
    )

    return enriched
