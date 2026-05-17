import json
import os
from datetime import datetime

# ★追加（DB連携：安全設計）
try:
    from core.snapshot_db import save_snapshot_db
    DB_ENABLED = True
except:
    DB_ENABLED = False


# =========================================================
# ■ SNAPSHOT SAVER (LEARNING ENABLED + DB READY)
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
    market_score: float = 0.0,
    final_score: float = 0.0,
    path="logs/snapshots"
):

    timestamp = datetime.now().isoformat()

    # =====================================================
    # ■ BUILD SNAPSHOT（学習用完全構造）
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
        },

        # =================================================
        # ■ MARKET LEARNING FIELDS（重要）
        # =================================================
        "market_score": market_score,
        "final_score": final_score,

        # ★追加：後で学習に使うための分類フラグ
        "is_success_market": (
            isinstance(evaluation, str) and evaluation == "success"
        ),
        "is_failure_market": (
            isinstance(evaluation, str) and evaluation == "failure"
        ),
    }

    # =====================================================
    # ■ FILE SAVE（安定保存）
    # =====================================================
    os.makedirs(path, exist_ok=True)

    filename = f"snapshot_{timestamp.replace(':', '-')}.json"
    full_path = os.path.join(path, filename)

    with open(full_path, "w", encoding="utf-8") as f:
        json.dump(snapshot, f, ensure_ascii=False, indent=2)

    # =====================================================
    # ■ DB SAVE（任意・非破壊）
    # =====================================================
    try:
        if DB_ENABLED:
            save_snapshot_db(
                user_text=user_text,
                reply=reply,
                evaluation=evaluation,
                meaning=meaning or {},
                market_score=market_score,
                final_score=final_score
            )
    except Exception as e:
        print("[SNAPSHOT DB ERROR]", e)

    # =====================================================
    # ■ PATTERN FEEDBACK（軽量学習）
    # =====================================================
    try:
        if isinstance(patterns, dict):

            # 成功・失敗の履歴を残す（学習用）
            if isinstance(evaluation, str):

                if evaluation == "success":
                    patterns["last_success"] = {
                        "text": user_text,
                        "score": final_score,
                        "market_score": market_score
                    }

                elif evaluation == "failure":
                    patterns["last_failure"] = {
                        "text": user_text,
                        "score": final_score,
                        "market_score": market_score
                    }

            # 差分ログ（改善トレース用）
            if isinstance(diff, dict):
                patterns["last_diff"] = diff

            # ★追加：学習用メタ情報
            patterns["last_market_score"] = market_score
            patterns["last_final_score"] = final_score

    except Exception as e:
        print("[SNAPSHOT PATTERN ERROR]", e)

    return full_path