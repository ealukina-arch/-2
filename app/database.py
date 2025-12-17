from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import DATABASE_URL

# Создание движка для работы с БД
engine = create_engine(
    DATABASE_URL,
    echo=False,  # Установите True для отладки SQL запросов
    pool_size=10,
    max_overflow=20
)

# Фабрика сессий
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Базовый класс для всех моделей
Base = declarative_base()


# Функция для получения сессии БД
def get_db():
    """Получить сессию БД для использования в эндпоинтах"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
