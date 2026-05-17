import time
import requests

from fastapi import FastAPI, Request
from openai import OpenAI

# =========================================================
# ■ 安全設定
# =========================================================
from config import (
    OPENAI_API_KEY,
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID
)

from core.pipeline import simple_pipeline
from core.memory import Memory
from core.snapshot import save_snapshot
from core.market_research import fetch_market_posts


# =========================================================
# ■ APP INIT
# =========================================================
app = FastAPI()

client = OpenAI(api_key=OPENAI_API_KEY)

memory = Memory(
    "memory/episodic.txt",
    "memory/operational.json",
    "memory/identity.json"
)


# =========================================================
# ■ Telegram重複防止
# =========================================================
PROCESSED_MESSAGE_IDS = set()
RECENT_TEXTS = {}
MAX_PROCESSED_IDS = 5000
TEXT_DUP_SECONDS = 15


# =========================================================
# ■ TELEGRAM SEND
# =========================================================
def send_telegram(chat_id, text):
    if not TELEGRAM_BOT_TOKEN:
        print("[WARN] TELEGRAM_BOT_TOKEN is missing")
        return

    try:
        print("[SEND_TELEGRAM]", str(text)[:120])

        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage",
            json={
                "chat_id": chat_id,
                "text": text
            },
            timeout=10
        )

    except Exception as e:
        print("[TELEGRAM ERROR]", e)


# =========================================================
# ■ BOT完全除外
# =========================================================
def is_bot_message(message: dict) -> bool:
    sender = message.get("from") or {}

    if sender.get("is_bot") is True:
        return True

    username = str(sender.get("username", "")).lower()
    if "bot" in username:
        return True

    return False


# =========================================================
# ■ 同一文面短時間重複防止
# =========================================================
def is_recent_duplicate(chat_id, text):
    key = f"{chat_id}:{text.strip().lower()}"
    now = time.time()

    if key in RECENT_TEXTS:
        diff = now - RECENT_TEXTS[key]
        if diff < TEXT_DUP_SECONDS:
            return True

    RECENT_TEXTS[key] = now

    # 古い履歴削除
    expired = []
    for k, ts in RECENT_TEXTS.items():
        if now - ts > 60:
            expired.append(k)

    for k in expired:
        del RECENT_TEXTS[k]

    return False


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
        message_id = message.get("message_id")

        if not chat_id or not text:
            return {"ok": True}

        text_clean = text.strip().lower()

        # =====================================================
        # ■ BOT遮断
        # =====================================================
        if is_bot_message(message):
            return {"ok": True}

        # =====================================================
        # ■ message_id重複防止
        # =====================================================
        if message_id in PROCESSED_MESSAGE_IDS:
            print("[BLOCKED MESSAGE_ID DUP]", message_id)
            return {"ok": True}

        PROCESSED_MESSAGE_IDS.add(message_id)

        if len(PROCESSED_MESSAGE_IDS) > MAX_PROCESSED_IDS:
            PROCESSED_MESSAGE_IDS.clear()

        # =====================================================
        # ■ 同一文面連投防止
        # =====================================================
        if is_recent_duplicate(chat_id, text):
            print("[BLOCKED TEXT DUP]", text[:50])
            return {"ok": True}

        # =====================================================
        # ■ 挨拶フィルター
        # =====================================================
        greetings = [
            "hello",
            "hi",
            "hey",
            "こんにちは",
            "こんばんは",
            "おはよう"
        ]

        if text_clean in greetings:
            send_telegram(chat_id, "こんにちは！今日はどんなアイデアを探していますか？")
            return {"ok": True}

        # =====================================================
        # ■ 市場データ取得
        # =====================================================
        try:
            market_posts = fetch_market_posts(text)
        except Exception as e:
            print("[MARKET FETCH ERROR]", e)
            market_posts = []

        # =====================================================
        # ■ PIPELINE
        # =====================================================
        try:
            result = simple_pipeline(client, text, market_posts)

            reply = result[0] if len(result) > 0 else ""
            evaluation = result[1] if len(result) > 1 else "failure"
            meaning = result[2] if len(result) > 2 else {}
            success_logs = result[3] if len(result) > 3 else []
            failure_logs = result[4] if len(result) > 4 else []
            ranked = result[5] if len(result) > 5 else []
            meta = result[6] if len(result) > 6 and isinstance(result[6], dict) else {}

        except Exception as e:
            print("[PIPELINE ERROR]", e)

            reply = "エラーが発生しました。時間をおいて再試行してください。"
            evaluation = "failure"
            meaning = {}
            success_logs = []
            failure_logs = []
            ranked = []
            meta = {}

        # =====================================================
        # ■ SNAPSHOT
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
            print("[SNAPSHOT ERROR]", e)

        # =====================================================
        # ■ メイン返信
        # =====================================================
        send_telegram(chat_id, reply)

        # =====================================================
        # ■ DEBUG
        # =====================================================
        elapsed = round(time.time() - start, 2)
        print(f"[OK] processed in {elapsed}s / message_id={message_id}")

        return {"ok": True}

    except Exception as e:
        print("[WEBHOOK ERROR]", e)
        return {"ok": True, "error": str(e)}