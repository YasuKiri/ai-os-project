import json
import os
from datetime import datetime


# =========================================================
# ■ SNAPSHOT SAVER (LEARNING ENABLED)
# =========================================================
def save_snapshot(
    mode: str,
    user_text: str,
    reply: str,
    memory_text: str,
    patterns: dict,
    evaluation: dict,
    diff: dict,
    success_logs=None,
    failure_logs=None,
    meaning=None,
    path="logs/snapshots"
):

    timestamp = datetime.now().isoformat()

    # =====================================================
    # ■ BUILD SNAPSHOT
    # =====================================================
    snapshot = {
        "timestamp": timestamp,
        "mode": mode,
        "user_text": user_text,
        "reply": reply,
        "memory_snapshot": memory_text,
        "evaluation": evaluation,
        "meaning": meaning,

        "patterns": patterns,
        "diff": diff,

        "logs": {
            "success_logs": success_logs or [],
            "failure_logs": failure_logs or []
        }
    }

    # =====================================================
    # ■ SAVE FILE
    # =====================================================
    os.makedirs(path, exist_ok=True)

    filename = f"snapshot_{timestamp.replace(':', '-')}.json"
    full_path = os.path.join(path, filename)

    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)

    # =====================================================
    # ■ OPTIONAL: LIGHTWEIGHT PATTERN FEEDBACK
    # =====================================================
    try:
        if evaluation == "success":
            patterns["last_success"] = user_text

        elif evaluation == "failure":
            patterns["last_failure"] = user_text

        # diffがある場合のみ軽く記録
        if isinstance(diff, dict):
            patterns["last_diff"] = diff

    except:
        pass

    return full_path