import json
import os


# =========================================================
# ■ SAFE VALUE CONVERSION
# =========================================================
def safe_float(v):

    if v is None:
        return 0.0

    try:
        return float(v)
    except:
        return 0.0


# =========================================================
# ■ LOAD LOGS
# =========================================================
def load_logs(path="logs/snapshots"):

    if not os.path.exists(path):
        return []

    files = [
        f for f in os.listdir(path)
        if f.endswith(".json")
    ]

    logs = []

    for f in files:
        try:
            with open(os.path.join(path, f), "r", encoding="utf-8") as file:
                logs.append(json.load(file))
        except:
            continue

    return logs


# =========================================================
# ■ FEATURE EXTRACTION
# =========================================================
def extract_features(log):

    meaning = log.get("meaning", {}) or {}

    return {
        "evaluation": log.get("evaluation", "failure"),
        "pain": safe_float(meaning.get("pain_level", 0)),
        "money": safe_float(meaning.get("money_potential", 0)),
        "urgency": safe_float(meaning.get("urgency", 0)),
        "text": log.get("user_text", "")
    }


# =========================================================
# ■ SPLIT SUCCESS / FAILURE
# =========================================================
def split_logs(logs):

    success = []
    failure = []

    for log in logs:
        f = extract_features(log)

        if f["evaluation"] == "success":
            success.append(f)
        else:
            failure.append(f)

    return success, failure


# =========================================================
# ■ SAFE AVERAGE
# =========================================================
def calc_avg(data, key):

    if not data:
        return 0.0

    values = []

    for d in data:
        try:
            values.append(safe_float(d.get(key, 0)))
        except:
            continue

    if not values:
        return 0.0

    return sum(values) / len(values)


# =========================================================
# ■ STATISTICS BUILDER
# =========================================================
def build_stats(success, failure):

    return {
        "success_count": len(success),
        "failure_count": len(failure),

        "success_avg_pain": calc_avg(success, "pain"),
        "success_avg_money": calc_avg(success, "money"),
        "success_avg_urgency": calc_avg(success, "urgency"),

        "failure_avg_pain": calc_avg(failure, "pain"),
        "failure_avg_money": calc_avg(failure, "money"),
        "failure_avg_urgency": calc_avg(failure, "urgency"),
    }


# =========================================================
# ■ INSIGHT GENERATION
# =========================================================
def generate_insights(stats):

    insights = []

    # pain
    if stats["success_avg_pain"] > stats["failure_avg_pain"]:
        insights.append("painは成功に強く寄与している可能性")
    else:
        insights.append("pain単体の影響は弱い可能性")

    # money
    if stats["success_avg_money"] > stats["failure_avg_money"]:
        insights.append("money要素が収益成功に寄与")
    else:
        insights.append("money要素は弱い可能性")

    # urgency
    if stats["success_avg_urgency"] > stats["failure_avg_urgency"]:
        insights.append("urgencyが成功因子")
    else:
        insights.append("urgencyの影響は限定的")

    return insights


# =========================================================
# ■ MAIN PIPELINE
# =========================================================
def run_log_analysis():

    logs = load_logs()

    if not logs:
        return {
            "status": "no_data",
            "message": "ログが存在しません"
        }

    success, failure = split_logs(logs)

    stats = build_stats(success, failure)
    insights = generate_insights(stats)

    return {
        "stats": stats,
        "insights": insights
    }


# =========================================================
# ■ DEBUG RUN
# =========================================================
if __name__ == "__main__":

    result = run_log_analysis()

    print(json.dumps(result, indent=2, ensure_ascii=False))