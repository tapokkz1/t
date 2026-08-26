import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher, types, F
from aiogram.enums import ParseMode
from aiogram.filters import CommandStart, Command
from aiogram.utils.chat_action import ChatActionSender
from aiogram.client.default import DefaultBotProperties

from config import BOT_TOKEN, GEMINI_KEY, validate_config
from gemini_client import generate_smart_idea

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(name)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    welcome_text = (
        "🔥 **Йоу, салют!** На связи твой персональный генератор **имбовых идей**.\n\n"
        "Закидывай любую тему, проблему, стартап-мысль, задачу по учебе/бизнесу или просто напиши, "
        "о чем подумать — а я включу Gemini и выкачу тебе ультра-годный расклад без духоты и по фактам! 🚀\n\n"
        "👉 **Просто напиши мне свой запрос прямо сейчас!**"
    )
    await message.answer(welcome_text, parse_mode=ParseMode.MARKDOWN)


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    help_text = (
        "💡 **Как со мной воркать:**\n\n"
        "1. Пиши любую тему: например, *«Придумай идею для мобильного приложения с ИИ»*, "
        "*«Как замутить бизнес студенту без бюджета»*, *«Идея для вирусного рилса»*.\n"
        "2. Я думаю над задачей и выдаю структурированный концепт: фича, план реализации, профит и подводные камни.\n"
        "3. Хочешь докрутить — просто продолжай переписку!\n\n"
        "📌 **Команды:**\n"
        "/start — Запустить / перезапустить бота\n"
        "/help — Помощь и инфа о боте"
    )
    await message.answer(help_text, parse_mode=ParseMode.MARKDOWN)


@dp.message(F.text)
async def handle_idea_request(message: types.Message, bot: Bot):
    # Показываем статус «печатает» пока ждем ответ от Gemini
    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        user_query = message.text
        user_info = message.from_user.username or str(message.from_user.id)
        logger.info(f"Запрос от @{user_info}: {user_query[:60]}...")

        reply_text = await generate_smart_idea(user_query, GEMINI_KEY)

        # Telegram имеет ограничение в 4096 символов на одно сообщение
        if len(reply_text) <= 4000:
            try:
                await message.answer(reply_text, parse_mode=ParseMode.MARKDOWN)
            except Exception as e:
                logger.warning(f"Markdown parse error ({e}), sending raw text...")
                await message.answer(reply_text)
        else:
            # Разбиваем длинное сообщение на блоки
            for i in range(0, len(reply_text), 4000):
                chunk = reply_text[i:i + 4000]
                try:
                    await message.answer(chunk, parse_mode=ParseMode.MARKDOWN)
                except Exception:
                    await message.answer(chunk)


async def main():
    logger.info("=== Запуск Idea Telegram Bot (Gemini) ===")

    validate_config()

    if not BOT_TOKEN:
        logger.critical("Критическая ошибка: BOT_TOKEN пуст! Заполни BOT_TOKEN в .env и перезапусти.")
        return

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
    )

    # Сбрасываем старые накопившиеся сообщения
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Webhook сброшен. Запускаем Long Polling...")

    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logger.info("Сессия бота закрыта.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен пользователем.")
