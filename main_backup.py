import time
import traceback
import requests
from fastapi import FastAPI, Request
from openai import OpenAI

# =========================================================
# ■ CONFIG
# =========================================================
from config import OPENAI_API_KEY, TELEGRAM_BOT_TOKEN

from core.pipeline import simple_pipeline
from core.memory import Memory
from core.snapshot import save_snapshot
from core.market_research import fetch_market_posts

from core.learning_cluster import run_clustering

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

LEARNING_BUFFER = []

# 重複防止
PROCESSED_MESSAGES = set()


# =========================================================
# ■ HEALTH CHECK
# =========================================================
@app.get("/")
async def root():
    return {"status": "running"}


# =========================================================
# ■ TELEGRAM SEND
# =========================================================
def send_telegram(chat_id, text):
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"

        r = requests.post(
            url,
            json={
                "chat_id": chat_id,
                "text": str(text)[:4000]
            },
            timeout=15
        )

        print("[SEND]", r.status_code)

    except Exception as e:
        print("[TELEGRAM ERROR]", e)


# =========================================================
# ■ SAFE NORMALIZER
# =========================================================
def normalize_posts(posts):
    if not posts:
        return []

    out = []

    for p in posts:
        try:
            if isinstance(p, str):
                out.append({
                    "title": p[:80],
                    "text": p,
                    "pain": 0.5,
                    "money": 0.5
                })

            elif isinstance(p, dict):
                out.append({
                    "title": str(p.get("title", "")),
                    "text": str(p.get("text", "")),
                    "pain": float(p.get("pain", 0.5) or 0.5),
                    "money": float(p.get("money", 0.5) or 0.5),
                })
        except:
            continue

    return out


# =========================================================
# ■ CLUSTER
# =========================================================
def assign_cluster(logs):
    try:
        clusters = run_clustering(logs)
        if not clusters:
            return 0

        best_id = 0
        best_score = -1

        for c in clusters:
            try:
                score = float(c.get("avg_roi", 0)) + float(c.get("success_rate", 0))
                if score > best_score:
                    best_score = score
                    best_id = c.get("cluster_id", 0)
            except:
                continue

        return best_id

    except:
        return 0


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

    LEARNING_BUFFER.clear()


# =========================================================
# ■ WEBHOOK
# =========================================================
@app.post("/webhook")
async def webhook(req: Request):

    start = time.time()

    try:
        data = await req.json()
        message = data.get("message", {})

        message_id = message.get("message_id")
        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "")

        print("\n=========== NEW REQUEST ===========")
        print("message_id:", message_id)
        print("text:", text)

        if not chat_id or not text:
            return {"ok": True}

        # =========================================
        # 重複メッセージ防止
        # =========================================
        if message_id in PROCESSED_MESSAGES:
            print("[SKIP DUPLICATE]")
            return {"ok": True}

        PROCESSED_MESSAGES.add(message_id)

        # メモリ節約
        if len(PROCESSED_MESSAGES) > 500:
            PROCESSED_MESSAGES.clear()

        # =========================================
        # market research
        # =========================================
        try:
            raw_market_posts = fetch_market_posts(text)
        except:
            traceback.print_exc()
            raw_market_posts = []

        transformed = normalize_posts(raw_market_posts)

        # =========================================
        # main pipeline
        # =========================================
        try:
            result = simple_pipeline(client, text, transformed)

            if isinstance(result, tuple):
                reply = result[0]
                evaluation = result[1]
            else:
                reply = str(result)
                evaluation = "success"

        except Exception:
            traceback.print_exc()
            reply = "現在分析中です。少し時間を置いて再度試してください。"
            evaluation = "failure"

        # =========================================
        # telegram reply
        # =========================================
        send_telegram(chat_id, reply)

        # =========================================
        # snapshot
        # =========================================
        try:
            save_snapshot(
                mode="os",
                user_text=text,
                reply=reply,
                memory_text=memory.load("os"),
                patterns={},
                evaluation=evaluation,
                diff={}
            )
        except:
            pass

        # =========================================
        # learning
        # =========================================
        first = transformed[0] if transformed else {}

        LEARNING_BUFFER.append({
            "success": evaluation == "success",
            "roi": 1.0 if evaluation == "success" else 0.0,
            "features": {
                "pain": float(first.get("pain", 0.5)),
                "money": float(first.get("money", 0.5)),
            }
        })

        flush_learning()

        print(f"[OK] {round(time.time() - start, 2)} sec")

        return {"ok": True}

    except Exception as e:
        traceback.print_exc()

        try:
            send_telegram(chat_id, f"system error: {str(e)}")
        except:
            pass

        return {"ok": True}