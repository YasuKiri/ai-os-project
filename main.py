from fastapi import FastAPI, Request
import requests
import os
import time

from openai import OpenAI

from core.pipeline import simple_pipeline
from core.memory import Memory
from core.snapshot import save_snapshot

# =========================================================
# ■ APP INIT
# =========================================================
app = FastAPI()

# =========================================================
# ■ ENV
# =========================================================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

client = OpenAI(api_key=OPENAI_API_KEY)

memory = Memory(
    "memory/episodic.txt",
    "memory/operational.json",
    "memory/identity.json"
)

# =========================================================
# ■ WEBHOOK
# =========================================================
@app.post("/webhook")
async def webhook(req: Request):

    start_time = time.time()

    try:
        data = await req.json()
        message = data.get("message", {})

        chat_id = message.get("chat", {}).get("id")
        text = message.get("text", "")

        if not chat_id or not text:
            return {"ok": True}

        # =====================================================
        # ■ PIPELINE EXECUTION
        # =====================================================
        try:
            reply, evaluation, meaning, success_logs, failure_logs, ranked = simple_pipeline(
                client,
                text
            )
        except Exception as e:
            print("PIPELINE ERROR:", e)

            reply = "一時的なエラーが発生しました。少し時間をおいてもう一度送ってください。"
            evaluation = "failure"
            meaning = {}
            success_logs = []
            failure_logs = []
            ranked = []

        # =====================================================
        # ■ SNAPSHOT SAVE
        # =====================================================
        try:
            save_snapshot(
                mode="os",
                user_text=text,
                reply=reply,
                memory_text=memory.load("os"),
                patterns={},
                evaluation=evaluation,
                diff={},
                meaning=meaning,
                success_logs=success_logs,
                failure_logs=failure_logs
            )
        except Exception as e:
            print("SNAPSHOT ERROR:", e)

        # =====================================================
        # ■ TELEGRAM RESPONSE
        # =====================================================
        try:
            requests.post(
                f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": reply
                },
                timeout=10
            )
        except Exception as e:
            print("TELEGRAM ERROR:", e)

        # =====================================================
        # ■ MARKET RANKING (OPTIONAL)
        # =====================================================
        try:
            if ranked:

                top10 = ranked[:10]

                ranking_text = "📊 儲かる市場ランキングTOP10\n\n"

                for i, r in enumerate(top10, 1):
                    ranking_text += (
                        f"{i}. {r.get('cluster', 'unknown')}\n"
                        f"   score: {r.get('score', 0)}\n"
                        f"   pain: {r.get('pain', 0)} | "
                        f"money: {r.get('money', 0)} | "
                        f"urgency: {r.get('urgency', 0)}\n\n"
                    )

                requests.post(
                    f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
                    json={
                        "chat_id": chat_id,
                        "text": ranking_text
                    },
                    timeout=10
                )

        except Exception as e:
            print("RANKING ERROR:", e)

        elapsed = round(time.time() - start_time, 2)
        print(f"PROCESS TIME: {elapsed}s")

        return {"ok": True}

    except Exception as e:
        print("WEBHOOK ERROR:", e)

        return {
            "ok": True,
            "error": str(e)
        }