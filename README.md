# 💡 Gemini Smart Ideas Telegram Bot (aiogram 3)

Телеграм-бот, генерирующий нестандартные, инновационные и умные идеи на базе Google Gemini. Общается неформально со сленгом, раскладывает любую тему по фактам и дает четкий экшен-план.

## 🚀 Стек технологий
- **Python 3.12+**
- **aiogram 3.x** (Асинхронный фреймворк для Telegram Bot API)
- **Google Gemini API** (Основная модель: gemini-flash-latest, резервная: gemini-3.5-flash при 503 ошибке)
- **python-dotenv** (Загрузка конфигурации из .env)
- **aiohttp** (Асинхронные HTTP-запросы)

---

## ⚙️ Установка и настройка

1. Установите зависимости:
   `ash
   pip install -r requirements.txt
   `

2. Настройте файл .env:
   Скопируйте пример или отредактируйте .env:
   `env
   BOT_TOKEN=ваш_токен_бота_от_BotFather
   GEMINI_KEY=ваш_ключ_от_Google_AI_Studio
   `

3. Запустите бота:
   `ash
   python bot.py
   `

---

## 📂 Структура проекта
- ot.py — Точка входа, обработчики команд /start, /help и входящих сообщений (Long Polling, статус «печатает»).
- gemini_client.py — Асинхронный клиент для Gemini API с авто-переключением на gemini-3.5-flash при ошибке 503.
- prompts.py — Системный промпт (неформальный тон со сленгом, генерация умных идей).
- config.py — Чтение переменных окружения BOT_TOKEN и GEMINI_KEY через os.getenv.
- equirements.txt — Список зависимостей.
- .gitignore — Исключение .env, кэша и виртуального окружения.
- .env.example — Шаблон конфигурации.
