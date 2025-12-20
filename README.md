# Mountain Passes API (Спринт 2)

## Описание проекта

REST API для управления информацией о горных перевалах. Позволяет туристам:
- Добавлять информацию о новых перевалах
- Редактировать отправленные данные (если статус = 'new')
- Просматривать статус модерации
- Получать список своих отправок

## Технологические стек

- **Python 3.11+** - язык программирования
- **FastAPI** - веб-фреймворк
- **PostgreSQL** - база данных
- **SQLAlchemy** - ORM для работы с БД
- **Pydantic** - валидация данных
- **Uvicorn** - ASGI сервер

## Структура проекта

mountain_passes_api2/
├── app/
│ ├── init.py # Инициализация пакета
│ ├── main.py # Основной файл приложения с маршрутами
│ ├── database.py # Конфигурация БД и сессии
│ ├── models.py # SQLAlchemy модели
│ ├── schemas.py # Pydantic модели для валидации
│ └── config.py # Конфигурация приложения
├── tests/
│ ├── init.py
│ └── test_api.py # Тесты API
├── .env # Переменные окружения (не коммитить!)
├── .env.example # Пример переменных окружения
├── .gitignore # Игнор файлов для Git
├── requirements.txt # Зависимости Python
└── README.md # Этот файл

## Установка и настройка

### 1. Клонирование репозитория

git clone https://github.com/ealukina-arch/-2.git
cd mountain_passes_api2

### 2. Создание виртуального окружения (рекомендовано)

**Windows:**
python -m venv .venv
.venv\Scripts\activate
**Linux/macOS:**
python3 -m venv .venv
source .venv/bin/activate

### 3. Установка зависимостей

pip install -r requirements.txt

### 4. Настройка переменных окружения

1. Скопируйте файл `.env.example` в `.env`:
cp .env.example .env
2. Отредактируйте `.env` с вашими данными PostgreSQL:
FSTR_DB_HOST=localhost
FSTR_DB_PORT=5432
FSTR_DB_LOGIN=postgres
FSTR_DB_PASS=ваш_пароль
FSTR_DB_NAME=mountain_passes
### 5. Создание базы данных в PostgreSQL

Откройте DBeaver и выполните SQL-скрипт (см. выше в документации)

### 6. Запуск приложения

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

Приложение будет доступно по адресу: [**http://localhost:8000**](http://localhost:8000)

## API Методы

### 1. POST /submitData
**Добавить новый перевал**

Принимает JSON с информацией о перевале и сохраняет в БД.

**Пример запроса:**
curl -X POST "http://localhost:8000/submitData"
-H "Content-Type: application/json"
-d '{
"beauty_title": "Перевал Чойский",
"title": "Чойский",
"other_titles": "Ачийский",
"connect": "Соединяет долину Чои и долину Ачи",
"add_time": "2024-12-17T10:30:00",
"user": {
"email": "tourist@mail.ru",
"fam": "Иванов",
"name": "Иван",
"otc": "Иванович",
"phone": "+79991234567"
},
"coords": {
"latitude": 51.12345,
"longitude": 85.67890,
"height": 2500
},
"difficulty": {
"winter": "3A",
"spring": "2B",
"summer": "1B",
"autumn": "2A"
},
"images": [
{"image_url": "https://example.com/photo1.jpg"}
]
}'
**Ответ:**
{
"status": 1,
"message": "Перевал успешно добавлен",
"id": 1
}

### 2. GET /submitData/{id}
**Получить информацию о перевале по id**

Возвращает полную информацию о перевале, включая статус модерации.

**Пример запроса:**
curl -X GET "http://localhost:8000/submitData/1"
**Ответ:**
{
"id": 1,
"beauty_title": "Перевал Чойский",
"title": "Чойский",
"other_titles": "Ачийский",
"connect": "Соединяет долину Чои и долину Ачи",
"add_time": "2024-12-17T10:30:00",
"status": "new",
"user": {
"id": 1,
"email": "tourist@mail.ru",
"fam": "Иванов",
"name": "Иван",
"otc": "Иванович",
"phone": "+79991234567"
},
"coords": [
{
"id": 1,
"latitude": 51.12345,
"longitude": 85.67890,
"height": 2500
}
],
"difficulty_levels": [
{
"id": 1,
"winter": "3A",
"spring": "2B",
"summer": "1B",
"autumn": "2A"
}
],
"images": [
{
"id": 1,
"image_url": "https://example.com/photo1.jpg",
"add_time": "2024-12-17T10:30:00"
}
]
}

### 3. PATCH /submitData/{id}
**Отредактировать перевал (только если статус = 'new')**

Позволяет обновить информацию о перевале. Редактировать можно все поля, кроме ФИО, email и телефона пользователя.

**Пример запроса:**
curl -X PATCH "http://localhost:8000/submitData/1"
-H "Content-Type: application/json"
-d '{
"title": "Чойский (обновлено)",
"beauty_title": "Красивый перевал Чойский",
"coords": {
"latitude": 51.12350,
"longitude": 85.67895,
"height": 2505
}
}'
**Ответ успеха:**
{
"state": 1,
"message": "Перевал успешно обновлен"
}
**Ответ ошибки:**
{
"state": 0,
"message": "Редактирование возможно только для перевалов со статусом 'new'. Текущий статус: 'accepted'"
}
### 4. GET /submitData/?user__email=email
**Получить все перевалы пользователя**

Возвращает список всех перевалов, отправленных пользователем с указанным email.

**Пример запроса:**
curl -X GET "http://localhost:8000/submitData/?user__email=tourist@mail.ru"
**Ответ:**
[
{
"id": 1,
"title": "Чойский",
"status": "new",
"add_time": "2024-12-17T10:30:00"
},
{
"id": 2,
"title": "Кемеройский",
"status": "accepted",
"add_time": "2024-12-16T15:20:00"
}
]
## Swagger документация

Интерактивная документация доступна по адресу:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

В Swagger UI вы можете протестировать все методы API прямо в браузере.

## Статусы модерации

- `new` - новый перевал (можно редактировать)
- `pending` - ожидает модерации
- `accepted` - принят
- `rejected` - отклонён

## Работа с Git

### Создание веток

Создать новую ветку для фичи
git checkout -b feature/название-фичи

Просмотр всех веток
git branch -a
### Коммиты

Добавить файлы в stage
git add файл.py

Или добавить все файлы
git add .

Сделать коммит
git commit -m "type: описание изменений"

Примеры:
feat: добавить новый метод
fix: исправить ошибку
docs: обновить документацию
style: форматирование кода
refactor: переработать код
### Отправка на GitHub

Отправить ветку на GitHub
git push origin feature/название-фичи

После merge в master
git push origin master
## Ошибки и решения

### Ошибка подключения к БД
sqlalchemy.exc.OperationalError
**Решение:** Проверьте данные в файле `.env` и убедитесь, что PostgreSQL запущен.

### Порт 8000 занят
Address already in use
**Решение:** Выполните:
Linux/macOS
lsof -i :8000
kill -9 <PID>

Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
## Тестирование

Примеры тестов находятся в папке `tests/`. Запуск:

С помощью pytest
pytest

С логированием
pytest -v

С покрытием
pytest --cov=app

## Тесты
pip install -r requirements.txt
pytest

## Публикация на Render

Сервис задеплоен на Render.

- Базовый URL: https://mountain-passes-api.onrender.com
- Swagger-документация: https://mountain-passes-api.onrender.com/docs

### Примеры запросов (хостинг)

Проверка работоспособности сервиса:

curl "https://mountain-passes-api.onrender.com/health"


Создание нового перевала:

curl -X POST "https://mountain-passes-api.onrender.com/submitData"
-H "Content-Type: application/json"
-d '{
"beauty_title": "пер.",
"title": "Тестовый перевал",
"other_titles": "",
"connect": "",
"add_time": null,
"user": {
"email": "test@example.com",
"fam": "Иванов",
"name": "Иван",
"otc": "Иванович",
"phone": "+79990000000"
},
"coords": {
"latitude": 55.0,
"longitude": 37.0,
"height": 1000
},
"difficulty": {
"winter": "1A",
"spring": null,
"summer": "1A",
"autumn": null
},
"images": [
{"image_url": "http://example.com/1.jpg"}
]
}'

Получение перевала по id:
curl "https://mountain-passes-api.onrender.com/submitData/1"

undefined
