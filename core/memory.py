import json
from datetime import datetime

def safe_read_text(path, limit=None):
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = f.read()

            # 🔥 LLM指示文ブロック除去
            bad_patterns = [
                "Conduct a comprehensive",
                "market analysis",
                "SWOT",
                "PESTEL",
                "You are a"
            ]

            for b in bad_patterns:
                data = data.replace(b, "")

            return data if limit is None else data[-limit:]

    except:
        return ""


class Memory:

    def __init__(self, episodic_path, operational_path, identity_path):
        self.episodic_path = episodic_path
        self.operational_path = operational_path
        self.identity_path = identity_path

    def load(self, mode: str):

        memory_parts = []

        if mode == "human":
            memory_parts.append(
                safe_read_text(self.episodic_path, 500)
            )

        elif mode == "strategy":
            memory_parts.append(
                safe_read_text(self.operational_path, 800)
            )
            memory_parts.append(
                safe_read_text(self.episodic_path, 500)
            )

        else:
            memory_parts.append(
                safe_read_text(self.identity_path, 500)
            )
            memory_parts.append(
                safe_read_text(self.operational_path, 500)
            )
            memory_parts.append(
                safe_read_text(self.episodic_path, 500)
            )

        return "\n".join(memory_parts)