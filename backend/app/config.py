from dotenv import load_dotenv
from typing import List
import os
from pydantic_settings import BaseSettings
env_path = os.path.join(os.path.dirname(__file__), ".env")
print(f"Загружаем .env из {env_path}")
load_dotenv(env_path)
class Settings(BaseSettings):
    # URL для подключения к базе данных
    # Формат: postgresql+asyncpg://username:password@host:port/database
    DATABASE_URL: str

    # Токен Telegram-бота – его нужно указать через переменные окружения
    TELEGRAM_BOT_TOKEN: str
    ADMIN_IDS: List[int]
    FRONT_SITE: str = "http://localhost:8000"
    
    # JWT настройки
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60  # время жизни токена в минутах
    TG_API_SITE: str
    AXLE_TOKEN: str
    class Config:
        env_file = env_path  # переменные окружения берутся из файла .env

    def get_webhook_url(self) -> str:
        """Возвращает URL вебхука с кодированием специальных символов."""
        return f"{self.FRONT_SITE}/webhook"

    def get_tg_api_url(self) -> str:
        """Возвращает URL вебхука с кодированием специальных символов."""
        return f"{self.TG_API_SITE}/bot{self.TELEGRAM_BOT_TOKEN}"


settings = Settings()
# Убираем вывод чувствительных данных в продакшене
if os.getenv("DEBUG", "false").lower() == "true":
    print("Проверка TELEGRAM_BOT_TOKEN:", settings.TELEGRAM_BOT_TOKEN[:10] + "..." if settings.TELEGRAM_BOT_TOKEN else "не установлен")
    print("Проверка JWT_SECRET_KEY:", settings.JWT_SECRET_KEY[:10] + "..." if settings.JWT_SECRET_KEY else "не установлен")