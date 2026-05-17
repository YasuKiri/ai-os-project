import os
from dotenv import load_dotenv

# .env を読み込む
load_dotenv()

# =========================================================
# ■ 安全取得関数（壊れた.envを検知）
# =========================================================
def get_env(key: str):
    value = os.getenv(key)

    if not value:
        raise RuntimeError(f"[ENV ERROR] {key} is missing")

    # 改行や異常値を検知
    if "\n" in value or "\r" in value:
        raise RuntimeError(f"[ENV ERROR] {key} contains invalid newline")

    return value


# =========================================================
# ■ 必須環境変数
# =========================================================
OPENAI_API_KEY = get_env("OPENAI_API_KEY")
TELEGRAM_BOT_TOKEN = get_env("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = get_env("TELEGRAM_CHAT_ID")
