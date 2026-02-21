import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN: str = os.environ.get("TELEGRAM_BOT_TOKEN", "")
if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN is missing in .env")

allowed_users_env = os.environ.get("ALLOWED_USERS", "")
if not allowed_users_env:
    raise ValueError("ALLOWED_USERS is missing in .env")
ALLOWED_USERS: list[int] = [int(x.strip()) for x in allowed_users_env.split(",")]

OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY", "")
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is missing in .env")

OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
MAX_HISTORY: int = int(os.getenv("MAX_HISTORY", "20"))
MAX_TOKENS: int = int(os.getenv("MAX_TOKENS", "4096"))
TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.7"))

LETTERBOXD_USERNAME: str = os.getenv("LETTERBOXD_USERNAME", "")
