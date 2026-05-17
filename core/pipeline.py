import traceback

from core.prompt_builder import build_system_prompt, build_user_prompt
from core.memory import Memory
from core.evaluator import judge_success, analyze_meaning

from core.market_research import fetch_market_posts
from core.market_scorer import aggregate_market_posts

# ★ ranking（意味ベース）
from core.semantic_ranker import rank_posts_by_meaning

# ★ ② ノイズ除去
from core.ranking_cleaner import clean_rankings

from core.cluster_labeler import label_cluster
from core.cluster_competitor import compare_clusters
from core.market_debate import run_market_debate
from core.mvp_generator import generate_mvp

from core.market_logger import create_market_log, append_market_log
from core.scoring import update_weights


# =========================================================
# ■ SAFE LLM CALL
# =========================================================
def safe_llm_call(client, system_prompt, user_prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.3
        )
        return response.choices[0].message.content, None

    except Exception:
        traceback.print_exc()
        return "現在一時的に応答生成に失敗しました。", "llm_error"


# =========================================================
# ■ SELF HEAL
# =========================================================
def self_heal_decision(evaluation, meaning, patterns):
    bias = patterns.get("score_bias", 1.0)

    if evaluation == "failure":
        return {"action": "explore", "diff": 0.7 * bias}

    if meaning.get("money_potential", 0) < 0.3:
        return {"action": "boost_money", "diff": 1.2 * bias}

    return {"action": "stable", "diff": 1.0 * bias}


# =========================================================
# ■ MARKET PIPELINE（FINAL STABLE + CLEAN RANKING）
# =========================================================
def run_market_pipeline(client, text, diff, market_posts=None):

    keywords = [
        "市場", "ビジネス", "起業", "稼ぐ", "副業",
        "market", "business", "startup", "money"
    ]

    if not any(k in text.lower() for k in keywords):
        return [], [], None, None, {
            "market_score": 0.0,
            "market_type": "skip",
            "competition": 0.0,
            "willingness": 0.0,
            "diff": diff
        }

    try:
        market_posts = market_posts or []

        # =====================================================
        # ■ 市場スコア統合
        # =====================================================
        market_signal = aggregate_market_posts(market_posts, diff) or {}

        market_score = float(market_signal.get("score", 0.0))
        market_type = market_signal.get("signal", "unknown")

        avg_competition = float(market_signal.get("avg_competition", 0.0))
        avg_willingness = float(market_signal.get("avg_willingness", 0.0))

        # =====================================================
        # ■ diff補正（市場圧力）
        # =====================================================
        market_multiplier = 1 + min(market_score, 1.0) * 0.7
        adjusted_diff = float(diff) * market_multiplier

        # =====================================================
        # ■ ① MEANING RANKING（コア）
        # =====================================================
        ranked = rank_posts_by_meaning(
            market_posts,
            diff=adjusted_diff
        ) or []

        if not isinstance(ranked, list):
            ranked = []

        # =====================================================
        # ■ ② NOISE CLEANING（後処理）
        # =====================================================
        ranked = clean_rankings(ranked) or []

        # =====================================================
        # ■ TOP1
        # =====================================================
        top1 = ranked[0] if ranked else None

        # =====================================================
        # ■ clustering
        # =====================================================
        for r in ranked[:5]:
            try:
                r["label"] = label_cluster(client, r.get("raw_posts", []))
            except:
                r["label"] = "unknown"

        # =====================================================
        # ■ cluster comparison
        # =====================================================
        final_markets = compare_clusters(client, ranked[:5]) or []
        if not isinstance(final_markets, list):
            final_markets = []

        # =====================================================
        # ■ debate
        # =====================================================
        try:
            debate_result = run_market_debate(client, final_markets)
        except:
            debate_result = None

        # =====================================================
        # ■ MVP
        # =====================================================
        try:
            mvp_result = generate_mvp(client, debate_result, final_markets)
        except:
            mvp_result = {"error": "mvp_failed"}

        # =====================================================
        # ■ META
        # =====================================================
        meta = {
            "market_score": market_score,
            "market_type": market_type,
            "competition": avg_competition,
            "willingness": avg_willingness,
            "diff": adjusted_diff,
            "rank_count": len(ranked),
            "top_score": top1.get("final_score") if top1 else 0.0
        }

        return ranked, final_markets, debate_result, mvp_result, meta

    except Exception:
        traceback.print_exc()
        return [], [], None, None, {
            "market_score": 0.0,
            "market_type": "error",
            "competition": 0.0,
            "willingness": 0.0,
            "diff": diff
        }


# =========================================================
# ■ PIPELINE CORE
# =========================================================
def run_pipeline(
    client,
    text,
    mode,
    memory: Memory,
    success_logs,
    failure_logs,
    patterns,
    diff,
    market_posts=None
):

    system_prompt = build_system_prompt(mode)
    memory_text = memory.load(mode)

    # =====================================================
    # ■ MARKET ENGINE
    # =====================================================
    ranked, final_markets, debate_result, mvp_result, meta = run_market_pipeline(
        client, text, diff, market_posts
    )

    # =====================================================
    # ■ PROMPT
    # =====================================================
    success_text = "\n".join(x.get("text", "") for x in success_logs if isinstance(x, dict))
    failure_text = "\n".join(x.get("text", "") for x in failure_logs if isinstance(x, dict))
    pattern_text = "\n".join(f"{k}: {v}" for k, v in patterns.items())

    user_prompt = build_user_prompt(
        mode,
        text,
        memory_text,
        success_text,
        failure_text,
        pattern_text,
        diff
    )

    # =====================================================
    # ■ LLM
    # =====================================================
    reply, llm_error = safe_llm_call(client, system_prompt, user_prompt)

    # =====================================================
    # ■ EVALUATION
    # =====================================================
    try:
        evaluation = judge_success(client, text, reply)
    except:
        evaluation = "failure"

    try:
        meaning = analyze_meaning(client, text, reply)
    except:
        meaning = {
            "pain_level": 0,
            "money_potential": 0,
            "urgency": 0
        }

    # =====================================================
    # ■ SELF HEAL
    # =====================================================
    repair = self_heal_decision(evaluation, meaning, patterns)
    diff = repair["diff"]

    # =====================================================
    # ■ LOG
    # =====================================================
    log_entry = {
        "text": text,
        "reply": reply,
        "evaluation": evaluation,
        "meaning": meaning,
        "llm_error": llm_error,
        "market_meta": meta,
        "mvp": mvp_result,
        "repair_signal": repair
    }

    if evaluation == "success":
        success_logs.append(log_entry)
    else:
        failure_logs.append(log_entry)

    # =====================================================
    # ■ MARKET LOG
    # =====================================================
    try:
        market_log = create_market_log(
            text=text,
            ranked=ranked,
            final_markets=final_markets,
            mvp_result=mvp_result,
            evaluation=evaluation,
            meaning=meaning,
            repair_signal=repair
        )
        append_market_log(market_log)
    except:
        pass

    # =====================================================
    # ■ WEIGHT UPDATE
    # =====================================================
    try:
        update_weights(ranked, success=(evaluation == "success"))
    except:
        pass

    return (
        reply,
        evaluation,
        meaning,
        success_logs,
        failure_logs,
        ranked,
        final_markets,
        debate_result,
        mvp_result,
        diff,
        meta
    )


# =========================================================
# ■ GLOBAL STATE
# =========================================================
GLOBAL_SUCCESS_LOGS = []
GLOBAL_FAILURE_LOGS = []


# =========================================================
# ■ ENTRY POINT
# =========================================================
def simple_pipeline(client, text, market_posts=None):

    memory = Memory(
        "memory/episodic.txt",
        "memory/operational.json",
        "memory/identity.json"
    )

    return run_pipeline(
        client=client,
        text=text,
        mode="os",
        memory=memory,
        success_logs=GLOBAL_SUCCESS_LOGS,
        failure_logs=GLOBAL_FAILURE_LOGS,
        patterns={"score_bias": 1.0},
        diff=1.0,
        market_posts=market_posts
    )