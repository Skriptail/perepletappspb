# PEREPLËT 

## Технологии

### Backend
- **Python 3.11+**
- **FastAPI** — асинхронный web-фреймворк
- **SQLAlchemy** — ORM для работы с БД
- **asyncpg** — асинхронный драйвер PostgreSQL
- **Alembic** — миграции для базы данных(можно и ручками)
- **Pydantic** и **pydantic-settings** — валидация и работа с конфигами
- **python-dotenv** — работа с .env файлами
- **Uvicorn** — ASGI сервер для запуска FastAPI
- **aiohttp** — асинхронные HTTP-запросы
- **aiogram** — интеграция с Telegram Bot API
- **AxleCRM** — интеграция с CRM системой

### Frontend
- **Vue 3** — современный фронтенд-фреймворк
- **Vite** — быстрый сборщик и dev-сервер
- **TypeScript** — строгая типизация
- **Vuetify 3** — UI-компоненты
- **Pinia** — state-менеджер
- **Vue Router** — маршрутизация
- **Axios** — HTTP-клиент
- **Sass/SCSS** — стилизация

### Database
- **PostgreSQL** — основная база данных

## 🔧 Установка и настройка

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd realperepletspbv1
```

### 2. Настройка Backend

#### 2.1. Создание виртуального окружения

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

#### 2.2. Установка зависимостей

```bash
pip install -r requirements.txt
```

#### 2.3. Настройка переменных окружения

Создайте файл `backend/app/.env` на основе примера:

```bash
# База данных PostgreSQL
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/db

# Токен Telegram бота
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
# Токен AxleCRM API
AXLE_TOKEN=your_axle_token_here
```
#### 2.4. Настройка базы данных

Создайте базу данных PostgreSQL:

```sql
CREATE DATABASE perepletspbdb;
```

#### 2.5. Запуск миграций (если используется Alembic, если нет - ручками создать таблицы с нужными колонками)

```bash
alembic upgrade head
```

### 3. Настройка Frontend
npm run build для сборки в директории фронтенда
переносить на сервер рекомендую только собранный и оптимизированный вариант
---

## Запуск проекта

### Запуск Backend

```bash
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Backend будет доступен по адресу: `http://localhost:8000`

API документация: `http://localhost:8000/docs` либо 'http://localhost:8000/api/docs'

## Структура проекта

```
realperepletspbv1/
├── backend/
│   ├── app/
│   │   ├── api/              # API endpoints
│   │   │   ├── router.py     # Основные роуты
│   │   │   ├── schemas.py    # Pydantic схемы
│   │   │   ├── axle.py       # Интеграция с AxleCRM
│   │   │   └── utils.py      # Утилиты
│   │   ├── dao/              # Data Access Object
│   │   │   ├── models.py     # SQLAlchemy модели
│   │   │   ├── user_dao.py   # DAO для пользователей
│   │   │   └── database.py   # Настройка БД
│   │   ├── tg_bot/           # Telegram Bot handlers
│   │   ├── config.py         # Конфигурация
│   │   └── main.py           # Точка входа
│   ├── logs/                 # Логи приложения
│   └── requirements.txt      # Python зависимости
│
├── frontend/
│   ├── src/
│   │   ├── components/       # Vue компоненты
│   │   ├── pages/            # Страницы приложения
│   │   ├── stores/           # Pinia stores
│   │   ├── router/           # Vue Router
│   │   ├── styles/           # Стили
│   │   └── utils/            # Утилиты
│   ├── public/               # Статические файлы
│   └── package.json          # Node.js зависимости
│
└── README.md                 # Этот файл
```

---
## API Endpoints
Основные эндпоинты:

- `POST /api/register` - Регистрация нового пользователя
- `POST /api/auth` - Авторизация пользователя
- `GET /api/user/{telegram_id}` - насколько помню легаси щит (проверить/убрать)
- `GET /api/voucher` - Получить ваучер пользователя
- `POST /api/qr/scan` - Сканирование QR-кода
- `POST /api/coupon/redeem` - Погашение купона
- `GET /api/bonus-history` - История начисления бонусов
- `DELETE /user/{telegram_id}` - Удаление пользователя 
---

## Деплой

### Backend

1. Настройте переменные окружения на сервере
2. Установите зависимости: `pip install -r requirements.txt`
3. Настройте Nginx для отдачи статических файлов:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    root /path/to/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```
---

## 📄 Лицензия

Этот проект является приватным. Все права защищены.

---


