from fastapi import FastAPI, Request
import traceback
import time

from core.telegram_handler import process_message


# =========================================================
# ■ INIT
# =========================================================
app = FastAPI()


# =========================================================
# ■ HEALTH CHECK
# =========================================================
@app.get("/")
async def root():
    return {
        "status": "running",
        "system": "ai-os"
    }


# =========================================================
# ■ WEBHOOK
# =========================================================
@app.post("/webhook")
async def webhook(req: Request):

    start = time.time()

    try:

        data = await req.json()

        await process_message(data)

        print(f"[WEBHOOK OK] {round(time.time() - start, 2)} sec")

        return {"ok": True}

    except Exception as e:

        traceback.print_exc()

        print("[WEBHOOK ERROR]", e)

        return {
            "ok": False,
            "error": str(e)
        }