import json
from datetime import datetime


# =========================================================
# ■ SAFE READ JSON
# =========================================================
def safe_read_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

            if isinstance(default, list) and not isinstance(data, list):
                return default

            if isinstance(default, dict) and not isinstance(data, dict):
                return default

            return data

    except:
        return default


# =========================================================
# ■ SAFE READ TEXT
# =========================================================
def safe_read_text(path, limit=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = f.read()
            return data if limit is None else data[-limit:]
    except:
        return ""


# =========================================================
# ■ MEMORY CORE
# =========================================================
class Memory:

    def __init__(self, episodic_path, operational_path, identity_path):
        self.episodic_path = episodic_path
        self.operational_path = operational_path
        self.identity_path = identity_path

    # =====================================================
    # ■ LOAD
    # =====================================================
    def load(self, mode: str):

        memory_parts = []

        if mode == "human":

            memory_parts.append(
                "RECENT:\n" + safe_read_text(self.episodic_path, 500)
            )

        elif mode == "strategy":

            memory_parts.append(
                "OPERATIONAL:\n" + safe_read_text(self.operational_path)
            )

            memory_parts.append(
                "RECENT:\n" + safe_read_text(self.episodic_path, 800)
            )

        else:

            memory_parts.append(
                "IDENTITY:\n" + safe_read_text(self.identity_path)
            )

            memory_parts.append(
                "OPERATIONAL:\n" + safe_read_text(self.operational_path)
            )

            memory_parts.append(
                "EPISODIC:\n" + safe_read_text(self.episodic_path, 1000)
            )

        return "\n\n".join(memory_parts)

    # =====================================================
    # ■ WRITE (NEW - IMPORTANT)
    # =====================================================
    def save_event(self, event_type: str, data: dict):

        entry = {
            "time": datetime.utcnow().isoformat(),
            "type": event_type,
            "data": data
        }

        with open(self.episodic_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # =====================================================
    # ■ SAVE SUCCESS
    # =====================================================
    def save_success(self, text: str, reply: str, meaning: dict):

        self.save_event("success", {
            "text": text,
            "reply": reply,
            "meaning": meaning
        })

    # =====================================================
    # ■ SAVE FAILURE
    # =====================================================
    def save_failure(self, text: str, reply: str, reason: str):

        self.save_event("failure", {
            "text": text,
            "reply": reply,
            "reason": reason
        })