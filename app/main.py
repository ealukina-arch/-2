from fastapi import FastAPI, HTTPException, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from typing import List, Optional
from datetime import datetime
import logging

from app.database import get_db, Base, engine
from app.models import User, Pass, Coords, DifficultyLevel, Image
from app.schemas import (
    PassCreate, PassResponse, SubmitDataResponse,
    UpdatePassResponse, PassResponseSimple, PassUpdate
)

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создание таблиц (если их ещё нет)
Base.metadata.create_all(bind=engine)

# Создание приложения FastAPI
app = FastAPI(
    title="Mountain Passes API",
    description="API для управления информацией о горных перевалах",
    version="2.0.0"
)


# ==================== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ====================

def get_or_create_user(db: Session, user_data: dict) -> User:
    """Получить или создать пользователя"""
    user = db.query(User).filter(User.email == user_data['email']).first()
    if not user:
        user = User(
            email=user_data['email'],
            fam=user_data['fam'],
            name=user_data['name'],
            otc=user_data.get('otc'),
            phone=user_data['phone']
        )
        db.add(user)
        db.flush()  # Чтобы получить id без коммита
    return user


# ==================== МАРШРУТЫ (ENDPOINTS) ====================

@app.get("/", tags=["Service"])
def read_root():
    """Проверка работы API"""
    return {
        "message": "Mountain Passes API is running",
        "version": "2.0.0",
        "endpoints": [
            "POST /submitData - Добавить перевал",
            "GET /submitData/{id} - Получить перевал по id",
            "PATCH /submitData/{id} - Отредактировать перевал",
            "GET /submitData/?user__email=email - Получить перевалы пользователя"
        ]
    }


@app.get("/health", tags=["Service"])
def health_check():
    """Проверка здоровья приложения"""
    return {"status": "healthy"}


# ==================== СПРИНТ 1: ОСНОВНОЙ ФУНКЦИОНАЛ ====================

@app.post("/submitData", response_model=SubmitDataResponse, tags=["Passes"])
def submit_data(pass_data: PassCreate, db: Session = Depends(get_db)):
    """
    Добавить новый перевал

    Принимает JSON с информацией о перевале и создает запись в БД.

    Параметры:
    - beauty_title: красивое название
    - title: название перевала
    - other_titles: другие названия
    - connect: связь с другими объектами
    - add_time: время добавления
    - user: данные пользователя (email, fam, name, otc, phone)
    - coords: координаты (latitude, longitude, height)
    - difficulty: уровни сложности (winter, spring, summer, autumn)
    - images: список фотографий
    """
    try:
        # Получаем или создаем пользователя
        user = get_or_create_user(db, pass_data.user.dict())

        # Создаем перевал
        new_pass = Pass(
            beauty_title=pass_data.beauty_title,
            title=pass_data.title,
            other_titles=pass_data.other_titles,
            connect=pass_data.connect,
            add_time=pass_data.add_time if pass_data.add_time else datetime.utcnow(),
            status="new",
            user_id=user.id
        )
        db.add(new_pass)
        db.flush()

        # Добавляем координаты
        if pass_data.coords:
            coords = Coords(
                pass_id=new_pass.id,
                latitude=float(pass_data.coords.latitude),
                longitude=float(pass_data.coords.longitude),
                height=pass_data.coords.height
            )
            db.add(coords)

        # Добавляем уровни сложности
        if pass_data.difficulty:
            difficulty = DifficultyLevel(
                pass_id=new_pass.id,
                winter=pass_data.difficulty.winter,
                spring=pass_data.difficulty.spring,
                summer=pass_data.difficulty.summer,
                autumn=pass_data.difficulty.autumn
            )
            db.add(difficulty)

        # Добавляем изображения
        if pass_data.images:
            for image_data in pass_data.images:
                image = Image(
                    pass_id=new_pass.id,
                    image_url=image_data.image_url
                )
                db.add(image)

        # Сохраняем все в БД
        db.commit()

        logger.info(f"Pass created successfully with id={new_pass.id}")

        return SubmitDataResponse(
            status=1,
            message="Перевал успешно добавлен",
            id=new_pass.id
        )

    except IntegrityError as e:
        db.rollback()
        logger.error(f"Database integrity error: {e}")
        return SubmitDataResponse(
            status=0,
            message="Ошибка целостности данных"
        )
    except Exception as e:
        db.rollback()
        logger.error(f"Error creating pass: {e}")
        return SubmitDataResponse(
            status=0,
            message=f"Ошибка при добавлении перевала: {str(e)}"
        )


# ==================== СПРИНТ 2: НОВЫЕ МЕТОДЫ ====================

@app.get("/submitData/{pass_id}", response_model=PassResponse, tags=["Passes"])
def get_pass(pass_id: int, db: Session = Depends(get_db)):
    """
    Получить информацию о перевале по id

    Возвращает полную информацию о перевале включая:
    - Основные данные (название, координаты, высота)
    - Статус модерации
    - Данные пользователя
    - Уровни сложности по сезонам
    - Список фотографий
    """
    pass_obj = db.query(Pass).filter(Pass.id == pass_id).first()

    if not pass_obj:
        raise HTTPException(status_code=404, detail="Перевал не найден")

    logger.info(f"Retrieved pass with id={pass_id}")
    return pass_obj


@app.patch("/submitData/{pass_id}", response_model=UpdatePassResponse, tags=["Passes"])
def update_pass(pass_id: int, pass_update: PassUpdate, db: Session = Depends(get_db)):
    """
    Отредактировать перевал (только если статус = 'new')

    Можно редактировать:
    - beauty_title
    - title
    - other_titles
    - connect
    - coords (координаты)
    - difficulty (уровни сложности)
    - images (фотографии)

    НЕЛЬЗЯ редактировать:
    - Данные пользователя (ФИО, email, телефон)

    Возвращает:
    - state: 1 если успешно, 0 если ошибка
    - message: сообщение об ошибке (если state = 0)
    """
    try:
        pass_obj = db.query(Pass).filter(Pass.id == pass_id).first()

        if not pass_obj:
            return UpdatePassResponse(
                state=0,
                message="Перевал не найден"
            )

        # Проверяем статус
        if pass_obj.status != "new":
            return UpdatePassResponse(
                state=0,
                message=f"Редактирование возможно только для перевалов со статусом 'new'. Текущий статус: '{pass_obj.status}'"
            )

        # Обновляем основные поля
        if pass_update.beauty_title is not None:
            pass_obj.beauty_title = pass_update.beauty_title
        if pass_update.title is not None:
            pass_obj.title = pass_update.title
        if pass_update.other_titles is not None:
            pass_obj.other_titles = pass_update.other_titles
        if pass_update.connect is not None:
            pass_obj.connect = pass_update.connect

        # Обновляем координаты
        if pass_update.coords:
            coords = db.query(Coords).filter(Coords.pass_id == pass_id).first()
            if coords:
                coords.latitude = float(pass_update.coords.latitude)
                coords.longitude = float(pass_update.coords.longitude)
                coords.height = pass_update.coords.height
            else:
                # Если координат нет, создаем новые
                new_coords = Coords(
                    pass_id=pass_id,
                    latitude=float(pass_update.coords.latitude),
                    longitude=float(pass_update.coords.longitude),
                    height=pass_update.coords.height
                )
                db.add(new_coords)

        # Обновляем уровни сложности
        if pass_update.difficulty:
            difficulty = db.query(DifficultyLevel).filter(DifficultyLevel.pass_id == pass_id).first()
            if difficulty:
                difficulty.winter = pass_update.difficulty.winter
                difficulty.spring = pass_update.difficulty.spring
                difficulty.summer = pass_update.difficulty.summer
                difficulty.autumn = pass_update.difficulty.autumn
            else:
                new_difficulty = DifficultyLevel(
                    pass_id=pass_id,
                    winter=pass_update.difficulty.winter,
                    spring=pass_update.difficulty.spring,
                    summer=pass_update.difficulty.summer,
                    autumn=pass_update.difficulty.autumn
                )
                db.add(new_difficulty)

        # Обновляем изображения (полная замена)
        if pass_update.images is not None:
            # Удаляем старые изображения
            db.query(Image).filter(Image.pass_id == pass_id).delete()

            # Добавляем новые
            for image_data in pass_update.images:
                image = Image(
                    pass_id=pass_id,
                    image_url=image_data.image_url
                )
                db.add(image)

        # Сохраняем изменения
        db.commit()

        logger.info(f"Pass with id={pass_id} updated successfully")

        return UpdatePassResponse(
            state=1,
            message="Перевал успешно обновлен"
        )

    except Exception as e:
        db.rollback()
        logger.error(f"Error updating pass: {e}")
        return UpdatePassResponse(
            state=0,
            message=f"Ошибка при обновлении перевала: {str(e)}"
        )


@app.get("/submitData/", response_model=List[PassResponseSimple], tags=["Passes"])
def get_passes_by_user(
        user__email: Optional[str] = Query(None, description="Email пользователя"),
        db: Session = Depends(get_db)
):
    """
    Получить все перевалы пользователя по email

    Параметр запроса:
    - user__email: email пользователя

    Возвращает список всех перевалов, отправленных этим пользователем
    """
    if not user__email:
        raise HTTPException(
            status_code=400,
            detail="Параметр user__email обязателен"
        )

    user = db.query(User).filter(User.email == user__email).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail=f"Пользователь с email '{user__email}' не найден"
        )

    passes = db.query(Pass).filter(Pass.user_id == user.id).all()

    logger.info(f"Retrieved {len(passes)} passes for user {user__email}")

    return passes


# ==================== ОБРАБОТКА ОШИБОК ====================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Обработчик HTTP исключений"""
    return {
        "status": 0,
        "message": exc.detail
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
