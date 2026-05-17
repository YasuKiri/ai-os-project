import json
import os
from datetime import datetime
from threading import Lock

# =========================================================
# ■ LOCK（同時書き込み防止）
# =========================================================
lock = Lock()


# =========================================================
# ■ SAFE JSON LOAD
# =========================================================
def safe_load_json(path: str):
    if not os.path.exists(path):
        return []

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except:
        return []


# =========================================================
# ■ APPEND JSON LOG（安全版）
# =========================================================
def append_json(path: str, data: dict, max_size: int = 5000):

    with lock:

        logs = safe_load_json(path)

        logs.append({
            "timestamp": datetime.utcnow().isoformat(),
            "data": data
        })

        # =====================================================
        # ■ LOG SIZE CONTROL（暴走防止）
        # =====================================================
        if len(logs) > max_size:
            logs = logs[-max_size:]

        os.makedirs(os.path.dirname(path), exist_ok=True)

        tmp_path = path + ".tmp"

        with open(tmp_path, "w", encoding="utf-8") as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)

        os.replace(tmp_path, path)


# =========================================================
# ■ CHAT LOG（構造化版）
# =========================================================
def save_chat(path: str, user: str, ai: str):

    entry = {
        "time": datetime.utcnow().isoformat(),
        "user": user[:2000],
        "ai": ai[:2000]
    }

    append_json(path, entry)


# =========================================================
# ■ EVENT LOG（AI OS用）
# =========================================================
def log_event(path: str, event_type: str, payload: dict):

    entry = {
        "type": event_type,
        "payload": payload
    }

    append_json(path, entry)


# =========================================================
# ■ ERROR LOG（専用）
# =========================================================
def log_error(path: str, error: str):

    entry = {
        "error": str(error)
    }

    append_json(path, entry)