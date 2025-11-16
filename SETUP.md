# Инструкция по настройке переменных окружения

## Backend (.env файл)

Создайте файл `backend/app/.env` со следующим содержимым:

```env
# База данных PostgreSQL
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/perepletspbdb
# Токен Telegram бота (получить у @BotFather)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
# Токен AxleCRM API
AXLE_TOKEN=your_axle_token_here
```

