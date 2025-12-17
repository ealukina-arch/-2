import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
# .env должен лежать в корне проекта (рядом с requirements.txt, README.md и т.п.)
load_dotenv()

# Конфигурация базы данных
DATABASE_HOST = os.getenv('FSTR_DB_HOST', 'localhost')
DATABASE_PORT = os.getenv('FSTR_DB_PORT', '5432')
DATABASE_LOGIN = os.getenv('FSTR_DB_LOGIN', 'postgres')
DATABASE_PASSWORD = os.getenv('FSTR_DB_PASS', 'password')
# ВАЖНО: тут уже стоит имя базы mountain_passes2
DATABASE_NAME = os.getenv('FSTR_DB_NAME', 'mountain_passes2')

# Строка подключения к БД для SQLAlchemy с драйвером psycopg (psycopg3)
# Вы ранее в requirements.txt указали psycopg[binary]
DATABASE_URL = (
    f"postgresql+psycopg://{DATABASE_LOGIN}:{DATABASE_PASSWORD}@"
    f"{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"
)

print(f"Database URL: {DATABASE_URL}")
