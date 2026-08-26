import logging
import aiohttp
from typing import Tuple, Dict, Any, Optional
from prompts import SYSTEM_PROMPT

logger = logging.getLogger(__name__)

PRIMARY_MODEL = "gemini-flash-latest"
FALLBACK_MODEL = "gemini-3.5-flash"
API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


async def _send_gemini_request(
    session: aiohttp.ClientSession,
    model: str,
    prompt: str,
    api_key: str
) -> Tuple[int, Dict[str, Any]]:
    """
    Отправляет POST-запрос к Google Gemini API.
    Возвращает (HTTP статус код, JSON словарь ответа).
    """
    url = f"{API_BASE_URL.format(model=model)}?key={api_key}"
    payload = {
        "system_instruction": {
            "parts": [
                {"text": SYSTEM_PROMPT}
            ]
        },
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"text": prompt}
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.85,
            "maxOutputTokens": 2048
        }
    }

    try:
        async with session.post(url, json=payload, timeout=aiohttp.ClientTimeout(total=60)) as resp:
            status = resp.status
            try:
                data = await resp.json()
            except Exception:
                text = await resp.text()
                data = {"error": {"message": text, "code": status}}
            return status, data
    except aiohttp.ClientResponseError as e:
        return e.status, {"error": {"message": str(e), "code": e.status}}
    except Exception as e:
        return 500, {"error": {"message": str(e), "code": 500}}


def _is_503_error(status: int, data: Dict[str, Any]) -> bool:
    """Проверяет, является ли ошибка 503 (в коде статуса или теле ответа)."""
    if status == 503:
        return True
    if isinstance(data, dict):
        err = data.get("error", {})
        code = err.get("code")
        status_str = str(err.get("status", ""))
        msg = str(err.get("message", ""))
        if code == 503 or "503" in status_str or "UNAVAILABLE" in status_str or "overloaded" in msg.lower():
            return True
    return False


async def generate_smart_idea(prompt: str, api_key: Optional[str]) -> str:
    """
    Генерирует умную идею через Gemini.
    Основная модель: gemini-flash-latest.
    При ошибке 503 переключается на резервную модель gemini-3.5-flash.
    """
    if not api_key:
        return (
            "Йоу, бро! 🛑 **GEMINI_KEY** не найден в переменных окружения или файле `.env`.\n"
            "Закинь ключ от Google AI Studio в `.env` и перезапусти меня, чтобы мы начали воркать!"
        )

    async with aiohttp.ClientSession() as session:
        # 1-я попытка: с основной моделью gemini-flash-latest
        logger.info(f"Отправка запроса к основной модели: {PRIMARY_MODEL}...")
        status, data = await _send_gemini_request(session, PRIMARY_MODEL, prompt, api_key)

        # Проверка на ошибку 503
        if _is_503_error(status, data):
            logger.warning(
                f"Модель {PRIMARY_MODEL} вернула ошибку 503 (Service Unavailable). "
                f"Повторяем запрос с резервной моделью {FALLBACK_MODEL}..."
            )
            status, data = await _send_gemini_request(session, FALLBACK_MODEL, prompt, api_key)

        if status != 200:
            error_data = data.get("error", {})
            error_msg = error_data.get("message", "Неизвестная ошибка")
            logger.error(f"Ошибка Gemini API (HTTP {status}): {error_msg}")
            return (
                f"Упс, бро! Нейронка споткнулась (код ошибки {status}):\n`{error_msg}`\n\n"
                "Попробуй повторить запрос через пару секунд!"
            )

        # Извлечение текста
        candidates = data.get("candidates", [])
        if candidates and "content" in candidates[0]:
            parts = candidates[0]["content"].get("parts", [])
            text_parts = [p.get("text", "") for p in parts if "text" in p]
            if text_parts:
                return "".join(text_parts).strip()

        # Проверка на блокировку цензурой / safety
        prompt_feedback = data.get("promptFeedback", {})
        block_reason = prompt_feedback.get("blockReason")
        if block_reason:
            logger.warning(f"Запрос заблокирован Gemini safety: {block_reason}")
            return (
                f"Бро, фильтры безопасности Gemini заблокировали ответ (`{block_reason}`). "
                "Давай переформулируем тему немного иначе!"
            )

        return "Хм, нейронка вернула пустой ответ. Давай накинь тему еще раз!"
