import json
from datetime import datetime


def append_json(path: str, data: dict):

    try:
        with open(path, "r", encoding="utf-8") as f:
            logs = json.load(f)
    except:
        logs = []

    logs.append(data)

    with open(path, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)


def save_chat(path: str, user: str, ai: str):

    with open(path, "a", encoding="utf-8") as f:
        f.write("\n====================\n")
        f.write(f"{datetime.now().isoformat()}\n")
        f.write(f"USER: {user}\n")
        f.write(f"AI: {ai}\n")