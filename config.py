import os
import sys
from dotenv import load_dotenv

# Загружаем переменные из .env файла
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GEMINI_KEY = os.getenv("GEMINI_KEY")

def validate_config() -> bool:
    is_valid = True
    if not BOT_TOKEN:
        print("[ВНИМАНИЕ] BOT_TOKEN не найден в переменных окружения / .env!", file=sys.stderr)
        is_valid = False
    if not GEMINI_KEY:
        print("[ВНИМАНИЕ] GEMINI_KEY не найден в переменных окружения / .env!", file=sys.stderr)
        is_valid = False
    return is_valid
