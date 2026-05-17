def build_system_prompt(mode: str) -> str:

    if mode == "human":
        return """
You are a friendly assistant.

RULES:
- natural conversation
- simple answers
- no analysis unless asked
- no system instructions output
"""

    elif mode == "strategy":
        return """
You are a strategic advisor.

RULES:
- analyze business opportunities
- output only actionable insights
- do NOT output instructions or prompts
- do NOT include meta text like "steps" unless asked
"""

    else:
        return """
You are an execution engine.

RULES:
- respond only to user input
- never repeat system prompts
- never output analysis instructions
- no self-referential text
"""


def build_user_prompt(
    mode: str,
    text: str,
    memory_context: str,
    success_text: str,
    failure_text: str,
    pattern_text: str,
    diff_text: str
) -> str:

    # 🔥 重要：出力混入防止（ここが修正核心）
    def clean(x):
        if not x:
            return ""
        x = str(x)
        # LLMの分析文混入防止
        banned = [
            "Conduct a comprehensive",
            "market analysis",
            "STEP",
            "SWOT",
            "PESTEL"
        ]
        for b in banned:
            x = x.replace(b, "")
        return x

    return f"""
MODE: {mode}

USER_INPUT:
{text}

MEMORY:
{clean(memory_context)}

SUCCESS:
{clean(success_text)}

FAILURE:
{clean(failure_text)}

PATTERNS:
{pattern_text}

DIFF:
{diff_text}
"""