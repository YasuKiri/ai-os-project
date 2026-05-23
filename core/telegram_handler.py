import time
import traceback
import requests

from openai import OpenAI

from config import OPENAI_API_KEY, TELEGRAM_BOT_TOKEN

from core.pipeline import simple_pipeline
from core.memory import Memory
from core.snapshot import save_snapshot
from core.market_research import fetch_market_posts
from core.learning_cluster import run_clustering
from core.router import detect_mode


# =========================================================
# ■ INIT
# =========================================================
client = OpenAI(api_key=OPENAI_API_KEY)

memory = Memory(
    "memory/episodic.txt",
    "memory/operational.json",
    "memory/identity.json"
)

LEARNING_BUFFER = []
PROCESSED_MESSAGES = set()


# =========================================================
# ■ CASUAL REPLY
# =========================================================
def casual_reply(text):

    system_prompt = """
あなたは自然な人間らしい会話AIです。

ルール:
- 短く返す
- 自然に会話する
- ビジネス分析しない
- 箇条書き禁止
- 人間っぽく
"""

    try:

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            temperature=0.7,
            timeout=20
        )

        return response.choices[0].message.content

    except:
        return "こんにちは！"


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
            timeout=20
        )

        print("[SEND]", r.status_code)

    except Exception as e:
        print("[TELEGRAM ERROR]")
        traceback.print_exc()


# =========================================================
# ■ NORMALIZE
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
# ■ LEARNING
# =========================================================
def flush_learning():

    global LEARNING_BUFFER

    if len(LEARNING_BUFFER) < 20:
        return

    try:
        run_clustering(LEARNING_BUFFER)

    except:
        traceback.print_exc()

    LEARNING_BUFFER.clear()


# =========================================================
# ■ MAIN PROCESS
# =========================================================
async def process_message(data):

    start = time.time()

    try:

        message = data.get("message", {})

        message_id = message.get("message_id")
        chat_id = message.get("chat", {}).get("id")
        text = str(message.get("text", "")).strip()

        print("\n=========== NEW REQUEST ===========")
        print("message_id:", message_id)
        print("text:", text)

        if not chat_id or not text:
            return

        # =========================================
        # DUPLICATE
        # =========================================
        if message_id in PROCESSED_MESSAGES:

            print("[SKIP DUPLICATE]")
            return

        PROCESSED_MESSAGES.add(message_id)

        if len(PROCESSED_MESSAGES) > 500:
            PROCESSED_MESSAGES.clear()

        # =========================================
        # ROUTER
        # =========================================
        mode = detect_mode(text)

        print("[MODE]", mode)

        # =========================================
        # HUMAN MODE
        # =========================================
        if mode == "human":

            reply = casual_reply(text)

            send_telegram(chat_id, reply)

            print("[HUMAN MODE]")
            print(f"[OK] {round(time.time() - start, 2)} sec")

            return

        # =========================================
        # MARKET RESEARCH
        # =========================================
        try:

            raw_market_posts = fetch_market_posts(text)

        except:

            traceback.print_exc()
            raw_market_posts = []

        transformed = normalize_posts(raw_market_posts)

        # =========================================
        # MAIN PIPELINE
        # =========================================
        try:

            result = simple_pipeline(
                client,
                text,
                transformed
            )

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
        # TELEGRAM
        # =========================================
        send_telegram(chat_id, reply)

        # =========================================
        # SNAPSHOT
        # =========================================
        try:

            save_snapshot(
                mode="os",
                user_text=text,
                reply=reply,
                memory_text=memory.load("os"),
                patterns={"mode": mode},
                evaluation=evaluation,
                diff={}
            )

        except:
            traceback.print_exc()

        # =========================================
        # LEARNING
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

        print("[MARKET MODE]")
        print(f"[OK] {round(time.time() - start, 2)} sec")

    except Exception as e:

        traceback.print_exc()

        try:
            send_telegram(chat_id, f"system error: {str(e)}")

        except:
            traceback.print_exc()