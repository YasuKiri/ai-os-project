import traceback

from config import OPENAI_API_KEY
from core.llm.openai_provider import OpenAIProvider


# =========================================================
# ■ LLM PROVIDER
# =========================================================
llm = OpenAIProvider(OPENAI_API_KEY)


# =========================================================
# ■ BUILD MARKET ARGUMENT
# =========================================================
def build_market_argument_prompt(label, sample):

    return f"""
あなたはスタートアップ創業者です。

この市場が「最も儲かる」と主張してください。

市場:
{label}

データ:
{sample}

以下を必ず含めてください:
- なぜ痛みが強いか
- なぜお金になるか
- なぜ今タイミングが良いか

一般論は禁止。
必ず市場データベースで議論してください。
"""


# =========================================================
# ■ BUILD JUDGE PROMPT
# =========================================================
def build_judge_prompt(arguments):

    judge_prompt = """
以下の市場主張を比較し、
最も勝つ市場を1つ選んでください。

評価基準:
- 市場痛み
- マネタイズ強度
- 緊急性
- 競争優位
- AIとの相性
"""

    for a in arguments:

        judge_prompt += f"""

市場:
{a['market']}

主張:
{a['argument']}

----------------------
"""

    judge_prompt += """

出力ルール:
- 勝者の市場名だけ出力
- 理由は不要
"""

    return judge_prompt


# =========================================================
# ■ RUN MARKET DEBATE
# =========================================================
def run_market_debate(client, clusters):
    """
    AI同士で市場議論を行い、
    最終勝者市場を決定する
    """

    if not clusters:
        return None

    # =====================================================
    # ■ ① ARGUMENT GENERATION
    # =====================================================
    arguments = []

    for c in clusters[:5]:

        try:

            label = c.get("label", "unknown")

            posts = c.get("raw_posts", [])

            sample = "\n".join([
                (
                    p.get("title", "") +
                    " " +
                    p.get("text", "")
                )
                for p in posts[:3]
            ])

            prompt = build_market_argument_prompt(
                label,
                sample
            )

            argument = llm.generate(
                system_prompt="""
あなたは市場分析AIです。
""",
                user_prompt=prompt,
                model="gpt-4o-mini",
                temperature=0.7
            )

            arguments.append({
                "market": label,
                "argument": argument
            })

        except Exception as e:

            print("[DEBATE ARG ERROR]")
            traceback.print_exc()

    # =====================================================
    # ■ EMPTY SAFE
    # =====================================================
    if not arguments:

        return {
            "winner": None,
            "arguments": []
        }

    # =====================================================
    # ■ ② JUDGE
    # =====================================================
    try:

        judge_prompt = build_judge_prompt(
            arguments
        )

        winner = llm.generate(
            system_prompt="""
あなたはVC投資審査AIです。
最も勝つ市場を選定してください。
""",
            user_prompt=judge_prompt,
            model="gpt-4o-mini",
            temperature=0.2
        ).strip()

    except Exception:

        print("[DEBATE JUDGE ERROR]")
        traceback.print_exc()

        winner = None

    # =====================================================
    # ■ RETURN
    # =====================================================
    return {
        "winner": winner,
        "arguments": arguments
    }