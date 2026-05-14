def generate_mvp(client, debate_result, final_markets):
    """
    勝ち市場 → MVPビジネスに変換する
    """

    if not final_markets and not debate_result:
        return None

    # =====================================================
    # ■ 1. 勝ち市場決定
    # =====================================================
    winner = None

    if debate_result and debate_result.get("winner"):
        winner = debate_result["winner"]

    if not winner and final_markets:
        winner = final_markets[0].get("label", "unknown")

    # =====================================================
    # ■ 2. 市場情報抽出
    # =====================================================
    market_data = str(final_markets[:3])

    debate_text = ""
    if debate_result:
        for a in debate_result.get("arguments", []):
            debate_text += f"\n{a.get('market')}: {a.get('argument')}"

    # =====================================================
    # ■ 3. MVP生成プロンプト
    # =====================================================
    prompt = f"""
あなたはトップクラスのスタートアップ創業者です。

以下の「勝ち市場」から、即収益化可能なMVPを設計してください。

# 勝ち市場
{winner}

# 市場データ
{market_data}

# AIディベート内容
{debate_text}

---

必ず以下を出力してください：

1. ターゲット顧客（1行）
2. 解決する痛み（超具体的）
3. MVPプロダクト案（シンプルに1つ）
4. 最小機能（3つ）
5. 収益モデル（月額 or 従量課金）
6. 最初の10人の獲得方法
7. なぜ今売れるか（タイミング）
"""

    # =====================================================
    # ■ 4. LLM生成
    # =====================================================
    try:
        res = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )

        return {
            "winner": winner,
            "mvp": res.choices[0].message.content
        }

    except Exception as e:
        print("[MVP GENERATION ERROR]", e)
        return {
            "winner": winner,
            "mvp": None
        }