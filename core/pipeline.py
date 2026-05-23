# =========================================================
# ■ PIPELINE
# =========================================================

import traceback
import time

from config import OPENAI_API_KEY

from core.prompt_builder import (
    build_system_prompt
)

from core.memory import (
    Memory
)

from core.evaluator import (
    judge_success,
    analyze_meaning
)

from core.market_logger import (
    create_market_log,
    append_market_log
)

from core.scoring import (
    update_weights
)

# =========================================================
# ■ PIPELINE IMPORT
# =========================================================
from core.pipelines.market_pipeline import (
    run_market_pipeline
)

# =========================================================
# ■ ROI ENGINE
# =========================================================
from core.decision.roi_engine import (
    enrich_roi
)

# =========================================================
# ■ EXECUTION ENGINE
# =========================================================
from core.decision.execution_engine import (
    enrich_execution
)

# =========================================================
# ■ MVP RANKER
# =========================================================
from core.decision.mvp_ranker import (
    rank_mvps,
    get_top_mvp,
    filter_high_roi_markets
)

# =========================================================
# ■ SUCCESS GATE
# =========================================================
from core.decision.success_gate import (
    SuccessGate
)

# =========================================================
# ■ SELF EVOLUTION
# =========================================================
from core.decision.self_evolution import (
    SelfEvolution
)

# =========================================================
# ■ LLM PROVIDER
# =========================================================
from core.llm.openai_provider import (
    OpenAIProvider
)

llm = OpenAIProvider(
    OPENAI_API_KEY
)

success_gate = SuccessGate()

self_evolution = SelfEvolution()


# =========================================================
# ■ SAFE LLM CALL
# =========================================================
def safe_llm_call(
    system_prompt,
    user_prompt,
    model="gpt-4o-mini",
    temperature=0.35
):

    try:

        started = time.time()

        reply = llm.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            model=model,
            temperature=temperature
        )

        latency = round(
            time.time() - started,
            3
        )

        return reply, None, latency

    except Exception:

        traceback.print_exc()

        return (
            "現在一時的に応答生成に失敗しました。",
            "llm_error",
            -1
        )


# =========================================================
# ■ BUILD MARKET CONTEXT
# =========================================================
def build_market_context(posts):

    if not posts:
        return "市場データなし"

    lines = []

    for p in posts[:5]:

        try:

            title = p.get(
                "title",
                ""
            )

            text = str(
                p.get(
                    "text",
                    ""
                )
            )[:300]

            pain = p.get(
                "pain",
                0
            )

            money = p.get(
                "money",
                0
            )

            urgency = p.get(
                "urgency",
                0
            )

            market_score = p.get(
                "market_score",
                0
            )

            lines.append(
                f"- {title}\n"
                f"内容: {text}\n"
                f"pain={pain} "
                f"money={money} "
                f"urgency={urgency} "
                f"market_score={market_score}"
            )

        except:

            traceback.print_exc()

    return "\n\n".join(lines)


# =========================================================
# ■ BUILD ROI CONTEXT
# =========================================================
def build_roi_context(
    final_markets
):

    if not final_markets:
        return "ROI分析なし"

    lines = []

    for market in final_markets[:5]:

        try:

            label = market.get(
                "label",
                "unknown"
            )

            roi_score = market.get(
                "roi_score",
                0
            )

            roi_level = market.get(
                "roi_level",
                "unknown"
            )

            execution_score = market.get(
                "execution_score",
                0
            )

            execution_level = market.get(
                "execution_level",
                "unknown"
            )

            final_score = market.get(
                "final_score",
                0
            )

            rank = market.get(
                "rank",
                "-"
            )

            signal = market.get(
                "investment_signal",
                "unknown"
            )

            execution_speed = market.get(
                "execution_speed",
                "unknown"
            )

            reasons = ", ".join(
                market.get(
                    "reasons",
                    []
                )[:3]
            )

            execution_reasons = ", ".join(
                market.get(
                    "execution_reasons",
                    []
                )[:3]
            )

            summary = market.get(
                "summary",
                ""
            )

            lines.append(
                f"[RANK {rank}] "
                f"{label}\n"

                f"FINAL_SCORE={final_score}\n"

                f"ROI={roi_score} "
                f"/ ROI_LEVEL={roi_level}\n"

                f"EXECUTION={execution_score} "
                f"/ EXEC_LEVEL={execution_level}\n"

                f"EXEC_SPEED={execution_speed}\n"

                f"SIGNAL={signal}\n"

                f"ROI理由={reasons}\n"

                f"EXECUTION理由="
                f"{execution_reasons}\n"

                f"{summary}"
            )

        except:

            traceback.print_exc()

    return "\n\n".join(lines)


# =========================================================
# ■ MEMORY LEARNING
# =========================================================
def build_learning_context(
    success_logs
):

    if not success_logs:
        return "成功履歴なし"

    lines = []

    for x in success_logs[-5:]:

        try:

            lines.append(
                f"質問: "
                f"{x.get('text', '')}\n"

                f"成功回答: "
                f"{x.get('reply', '')[:200]}"
            )

        except:
            pass

    return "\n\n".join(lines)


# =========================================================
# ■ BUILD USER PROMPT
# =========================================================
def build_pipeline_prompt(
    text,
    market_context,
    roi_context,
    learning_context
):

    return f"""
ユーザー質問:
{text}

以下は市場調査で取得した実データです。

一般論は禁止。
必ず市場データベースで回答してください。

【市場データ】
{market_context}

【ROI / EXECUTION分析】
{roi_context}

【過去の成功回答パターン】
{learning_context}

回答条件:
- 実データ優先
- ROIの高い市場を優先
- 実装可能性も考慮
- MVP視点を含める
- 収益化視点を含める
- AI活用余地を含める
- 具体例を入れる
- 箇条書きを使う
- 実行優先順位を含める
- なぜ今伸びるか説明する
- 一般論は禁止
"""