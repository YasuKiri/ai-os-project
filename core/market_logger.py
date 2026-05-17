import json
import os
from datetime import datetime


# =========================================================
# ■ PATH
# =========================================================
LOG_PATH = "memory/winning_markets.json"


# =========================================================
# ■ LOAD
# =========================================================
def load_logs():
    if not os.path.exists(LOG_PATH):
        return []

    try:
        with open(LOG_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return []


# =========================================================
# ■ SAVE
# =========================================================
def save_logs(logs):
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)


# =========================================================
# ■ CREATE MARKET LOG（学習用コア）
# =========================================================
def create_market_log(
    text,
    ranked,
    final_markets,
    mvp_result,
    evaluation,
    meaning,
    repair_signal
):

    top_market = final_markets[0] if final_markets else {}

    return {
        # -----------------------------------------------------
        # ■ META
        # -----------------------------------------------------
        "timestamp": datetime.now().isoformat(),
        "input_text": text,

        # -----------------------------------------------------
        # ■ MARKET STRUCTURE
        # -----------------------------------------------------
        "market": {
            "label": top_market.get("label", "unknown"),
            "features": {
                "pain": meaning.get("pain_level", 0),
                "money": meaning.get("money_potential", 0),
                "urgency": meaning.get("urgency", 0)
            }
        },

        # -----------------------------------------------------
        # ■ SCORING SNAPSHOT
        # -----------------------------------------------------
        "top_ranked": [
            {
                "text": r.get("text", ""),
                "score": r.get("final_score", 0)
            }
            for r in ranked[:5]
        ],

        # -----------------------------------------------------
        # ■ MVP RESULT
        # -----------------------------------------------------
        "mvp": mvp_result,

        # -----------------------------------------------------
        # ■ OUTCOME
        # -----------------------------------------------------
        "evaluation": evaluation,
        "meaning": meaning,

        # -----------------------------------------------------
        # ■ SELF-HEAL SIGNAL
        # -----------------------------------------------------
        "repair_signal": repair_signal,

        # -----------------------------------------------------
        # ■ LABEL
        # -----------------------------------------------------
        "is_winner": evaluation == "success"
    }


# =========================================================
# ■ APPEND LOG
# =========================================================
def append_market_log(entry):
    logs = load_logs()
    logs.append(entry)
    save_logs(logs)