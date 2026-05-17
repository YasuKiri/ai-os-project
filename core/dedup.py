import json
import os
import time
import threading

DEDUP_PATH = "memory/telegram_dedup.json"

_lock = threading.Lock()

# =========================================================
# ■ LOAD
# =========================================================
def load_seen():
    if not os.path.exists(DEDUP_PATH):
        return {}

    try:
        with open(DEDUP_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}


# =========================================================
# ■ SAVE
# =========================================================
def save_seen(data):
    os.makedirs(os.path.dirname(DEDUP_PATH), exist_ok=True)

    with open(DEDUP_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# =========================================================
# ■ CORE DEDUP（Telegram最適化版）
# =========================================================
def is_duplicate(
    text: str = None,
    update_id: int = None,
    ttl_sec: int = 3600
) -> bool:
    """
    Telegram用完全重複排除

    優先順位：
    1. update_id（最強）
    2. text hash（フォールバック）
    """

    with _lock:

        seen = load_seen()
        now = time.time()

        # =====================================================
        # ■ 古いデータ削除
        # =====================================================
        cleaned = {
            k: v for k, v in seen.items()
            if now - v < ttl_sec
        }

        # =====================================================
        # ■ KEY決定
        # =====================================================
        if update_id is not None:
            key = f"update:{update_id}"
        else:
            key = f"text:{hash(text)}"

        # =====================================================
        # ■ 重複判定
        # =====================================================
        if key in cleaned:
            save_seen(cleaned)
            return True

        cleaned[key] = now

        save_seen(cleaned)
        return False