import time
from fastapi import FastAPI, Request
from openai import OpenAI

# =========================================================
# ■ CONFIG
# =========================================================
from config import OPENAI_API_KEY

from core.pipeline import simple_pipeline
from core.memory import Memory
from core.snapshot import save_snapshot
from core.market_research import fetch_market_posts

from core.decision.engine import BusinessCandidate

from core.learning_cluster import run_clustering
from core.cluster.cluster_market_explorer import ClusterMarketExplorer
from core.cluster.cluster_market_filter import ClusterMarketFilter
from core.cluster.cluster_persona_engine import ClusterPersonaEngine

from core.simulation.market_simulator import MarketSimulator
from core.simulation.simulation_learning import SimulationLearning
from core.simulation.simulation_threshold import SimulationThreshold

from core.simulation.market_scoring import MarketScoring
from core.portfolio.portfolio_allocator import PortfolioAllocator


# =========================================================
# ■ INIT
# =========================================================
app = FastAPI()
client = OpenAI(api_key=OPENAI_API_KEY)

memory = Memory(
    "memory/episodic.txt",
    "memory/operational.json",
    "memory/identity.json"
)

explorer = ClusterMarketExplorer()
market_filter = ClusterMarketFilter()
persona_engine = ClusterPersonaEngine()

simulator = MarketSimulator()
sim_learning = SimulationLearning()
threshold_engine = SimulationThreshold()

scoring = MarketScoring()
allocator = PortfolioAllocator()

LEARNING_BUFFER = []


# =========================================================
# ■ SAFE NORMALIZER
# =========================================================
def normalize_posts(raw_market_posts):
    if not raw_market_posts:
        return []

    normalized = []

    for p in raw_market_posts:

        if isinstance(p, str):
            normalized.append({
                "title": p[:80],
                "text": p,
                "pain": 0.5,
                "money": 0.5,
                "urgency": 0.5,
                "clarity": 0.5,
                "competition": 0.5,
                "execution_cost": 0.5
            })

        elif isinstance(p, dict):
            normalized.append({
                "title": str(p.get("title", "")),
                "text": str(p.get("text", "")),
                "pain": float(p.get("pain", 0.5) or 0.5),
                "money": float(p.get("money", 0.5) or 0.5),
                "urgency": float(p.get("urgency", 0.5) or 0.5),
                "clarity": float(p.get("clarity", 0.5) or 0.5),
                "competition": float(p.get("competition", 0.5) or 0.5),
                "execution_cost": float(p.get("execution_cost", 0.5) or 0.5),
            })

    return normalized


# =========================================================
# ■ CLUSTER ASSIGNMENT（安全版）
# =========================================================
def assign_cluster(logs):
    try:
        clusters = run_clustering(logs)
    except:
        return 0

    if not clusters:
        return 0

    best_id = 0
    best_score = -1

    for c in clusters:
        try:
            score = float(c.get("avg_roi", 0)) * 0.5 + float(c.get("success_rate", 0)) * 0.5
        except:
            score = 0

        if score > best_score:
            best_score = score
            best_id = c.get("cluster_id", 0)

    return best_id


# =========================================================
# ■ PIPELINE（完全耐障害版）
# =========================================================
def run_cluster_pipeline(cluster_id, raw_market_posts):

    raw_market_posts = normalize_posts(raw_market_posts)

    if not raw_market_posts:
        return None, [], {}, {}, []

    explored = raw_market_posts

    # explorer
    try:
        if hasattr(explorer, "transform"):
            explored = explorer.transform(cluster_id, raw_market_posts)
    except:
        explored = raw_market_posts

    # filter
    try:
        if hasattr(market_filter, "apply"):
            explored = market_filter.apply(cluster_id, explored)
    except:
        pass

    filtered = explored

    # persona
    try:
        if hasattr(persona_engine, "set_cluster"):
            persona_engine.set_cluster(cluster_id)

        if hasattr(persona_engine, "transform"):
            filtered = persona_engine.transform(cluster_id, explored)
    except:
        filtered = explored

    if not filtered:
        filtered = raw_market_posts

    # candidates
    candidates = []

    for i, p in enumerate(filtered[:5]):
        try:
            candidates.append(
                BusinessCandidate(
                    id=str(i),
                    title=p.get("title", ""),
                    description=p.get("text", "")[:200],
                    pain=float(p.get("pain", 0.5)),
                    money=float(p.get("money", 0.5)),
                    urgency=float(p.get("urgency", 0.5)),
                    clarity=float(p.get("clarity", 0.5)),
                    competition=float(p.get("competition", 0.5)),
                    execution_cost=float(p.get("execution_cost", 0.5)),
                )
            )
        except:
            continue

    if not candidates:
        return None, filtered, {}, {}, []

    # simulation
    try:
        sim = simulator.simulate(cluster_id, candidates)
    except:
        sim = {}

    try:
        sim_learning.update(cluster_id, sim)
    except:
        pass

    # scoring
    try:
        ranked = scoring.rank(cluster_id, filtered[:5], sim)
        sim_score = scoring.analyze(cluster_id, sim)
    except:
        ranked = [{"item": p} for p in filtered[:5]]
        sim_score = {}

    # allocation
    try:
        allocation_result = allocator.allocate(cluster_id, ranked)
        allocation = allocation_result.get("allocations", [])
    except:
        allocation = [{"item": p, "weight": 1.0} for p in filtered[:3]]

    if not allocation:
        allocation = [{"item": p, "weight": 1.0} for p in filtered[:3]]

    # decision
    passed_candidates = []

    for i, a in enumerate(allocation[:3]):
        try:
            item = a.get("item", {})

            passed_candidates.append(
                BusinessCandidate(
                    id=str(i),
                    title=item.get("title", ""),
                    description=item.get("text", "")[:200],
                    pain=float(item.get("pain", 0.5)),
                    money=float(item.get("money", 0.5)),
                    urgency=float(item.get("urgency", 0.5)),
                    clarity=float(item.get("clarity", 0.5)),
                    competition=float(item.get("competition", 0.5)),
                    execution_cost=float(item.get("execution_cost", 0.5)),
                )
            )
        except:
            continue

    try:
        decision = persona_engine.decide(passed_candidates)
    except:
        decision = None

    return decision, filtered, sim, sim_score, allocation


# =========================================================
# ■ LEARNING
# =========================================================
def flush_learning():
    global LEARNING_BUFFER

    if len(LEARNING_BUFFER) < 20:
        return

    try:
        run_clustering(LEARNING_BUFFER)
    except:
        pass

    LEARNING_BUFFER = []


# =========================================================
# ■ WEBHOOK
# =========================================================
@app.post("/webhook")
async def webhook(req: Request):

    start = time.time()

    try:
        data = await req.json()
        message = data.get("message", {})

        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "")

        if not chat_id or not text:
            return {"ok": True}

        # market
        try:
            raw_market_posts = fetch_market_posts(text)
        except:
            raw_market_posts = []

        # cluster
        cluster_id = assign_cluster(LEARNING_BUFFER)

        # pipeline
        decision, transformed, sim, sim_score, allocation = run_cluster_pipeline(
            cluster_id,
            raw_market_posts
        )

        # LLM
        try:
            result = simple_pipeline(client, text, transformed)
            reply = result[0] if result else ""
            evaluation = result[1] if len(result) > 1 else "unknown"
        except:
            reply = ""
            evaluation = "unknown"

        # snapshot
        try:
            save_snapshot(
                mode="os",
                user_text=text,
                reply=reply,
                memory_text=memory.load("os"),
                patterns={
                    "cluster": cluster_id,
                    "simulation_score": sim_score,
                },
                evaluation=evaluation,
                diff={}
            )
        except:
            pass

        # learning
        first = transformed[0] if transformed else {}

        LEARNING_BUFFER.append({
            "success": evaluation == "success",
            "roi": 1.0 if evaluation == "success" else 0.0,
            "features": {
                "pain": float(first.get("pain", 0.5)),
                "money": float(first.get("money", 0.5)),
                "urgency": float(first.get("urgency", 0.5)),
                "clarity": float(first.get("clarity", 0.5)),
                "competition": float(first.get("competition", 0.5)),
                "execution_cost": float(first.get("execution_cost", 0.5)),
            }
        })

        flush_learning()

        print(f"[OK] {round(time.time() - start, 2)}s")

        return {
            "ok": True,
            "cluster": cluster_id,
            "allocation_size": len(allocation),
            "decision": getattr(decision, "selected_id", None),
            "posts": len(transformed)
        }

    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"ok": True, "error": str(e)}