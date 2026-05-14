from core.prompt_builder import build_system_prompt, build_user_prompt
from core.memory import Memory
from core.evaluator import judge_success, analyze_meaning

from core.need_scorer import score_posts
from core.market_research import fetch_market_posts

from core.cluster_labeler import label_cluster
from core.cluster_competitor import compare_clusters
from core.market_debate import run_market_debate
from core.mvp_generator import generate_mvp


# =========================================================
# ■ PIPELINE CORE (FULL AUTONOMOUS BUSINESS ENGINE)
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
    market_posts=None,
    analyzed_results=None
):

    system_prompt = build_system_prompt(mode)
    memory_text = memory.load(mode)

    # =====================================================
    # ■ 1. MARKET TRIGGER
    # =====================================================
    market_keywords = [
        "市場", "ビジネス", "起業", "稼ぐ", "副業",
        "market", "business", "startup", "money", "ai"
    ]

    should_analyze_market = any(k.lower() in text.lower() for k in market_keywords)

    ranked = []
    final_markets = []
    debate_result = None
    mvp_result = None

    # =====================================================
    # ■ 2. MARKET ANALYSIS PIPELINE
    # =====================================================
    if should_analyze_market:
        try:
            if market_posts is None:
                market_posts = fetch_market_posts()

            # -----------------------------
            # ① スコアリング
            # -----------------------------
            ranked = score_posts(
                market_posts,
                analyzed_results or [],
                text
            )

            # -----------------------------
            # ② ラベル生成
            # -----------------------------
            for r in ranked:
                try:
                    r["label"] = label_cluster(client, r.get("raw_posts", []))
                except Exception as e:
                    print("[LABEL ERROR]", e)
                    r["label"] = r.get("cluster", "unknown")

            # -----------------------------
            # ③ 勝ち市場抽出
            # -----------------------------
            final_markets = compare_clusters(client, ranked)

            # -----------------------------
            # ④ AIディベート
            # -----------------------------
            debate_result = run_market_debate(client, final_markets)

            # -----------------------------
            # ⑤ MVP生成（NEW）
            # -----------------------------
            mvp_result = generate_mvp(client, debate_result, final_markets)

        except Exception as e:
            print("[MARKET PIPELINE ERROR]", e)
            ranked = []
            final_markets = []
            debate_result = None
            mvp_result = None

    # =====================================================
    # ■ 3. PROMPT BUILD
    # =====================================================
    success_text = "\n".join(
        [x.get("text", "") for x in success_logs if isinstance(x, dict)]
    )

    failure_text = "\n".join(
        [x.get("text", "") for x in failure_logs if isinstance(x, dict)]
    )

    pattern_text = "\n".join(
        [f"{k}: {v}" for k, v in patterns.items()]
    )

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
    # ■ 4. LLM RESPONSE
    # =====================================================
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )

        reply = response.choices[0].message.content

    except Exception as e:
        print("[PIPELINE ERROR]", e)

        return (
            "現在システムが混み合っています。",
            "failure",
            {
                "reason": "api_error",
                "category": "system",
                "pain_level": 0.0,
                "money_potential": 0.0,
                "urgency": 0.0
            },
            success_logs,
            failure_logs,
            ranked,
            final_markets,
            debate_result,
            mvp_result
        )

    # =====================================================
    # ■ 5. EVALUATION
    # =====================================================
    try:
        evaluation = judge_success(client, text, reply)
        meaning = analyze_meaning(client, text, reply)
    except Exception as e:
        print("[EVAL ERROR]", e)

        evaluation = "failure"
        meaning = {
            "reason": "eval_error",
            "category": "system",
            "pain_level": 0.0,
            "money_potential": 0.0,
            "urgency": 0.0
        }

    # =====================================================
    # ■ 6. LOGGING
    # =====================================================
    log_entry = {
        "text": text,
        "reply": reply,
        "evaluation": evaluation,
        "meaning": meaning
    }

    if evaluation == "failure":
        failure_logs.append(log_entry)
    else:
        success_logs.append(log_entry)

    # =====================================================
    # ■ 7. RETURN
    # =====================================================
    return (
        reply,
        evaluation,
        meaning,
        success_logs,
        failure_logs,
        ranked,
        final_markets,
        debate_result,
        mvp_result
    )


# =========================================================
# ■ ENTRY POINT
# =========================================================
def simple_pipeline(client, text):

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
        success_logs=[],
        failure_logs=[],
        patterns={},
        diff={}
    )