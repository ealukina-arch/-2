from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime


class UserBase(BaseModel):
    """Базовая схема пользователя"""
    email: EmailStr
    fam: str
    name: str
    otc: Optional[str] = None
    phone: str


class UserCreate(UserBase):
    """Схема для создания пользователя"""
    pass


class UserResponse(UserBase):
    """Схема ответа пользователя"""
    id: int

    class Config:
        from_attributes = True


class CoordsCreate(BaseModel):
    """Схема для создания координат"""
    latitude: float
    longitude: float
    height: int


class CoordsResponse(CoordsCreate):
    """Схема ответа координат"""
    id: int

    class Config:
        from_attributes = True


class DifficultyCreate(BaseModel):
    """Схема для создания уровней сложности"""
    winter: Optional[str] = None
    spring: Optional[str] = None
    summer: Optional[str] = None
    autumn: Optional[str] = None


class DifficultyResponse(DifficultyCreate):
    """Схема ответа уровней сложности"""
    id: int

    class Config:
        from_attributes = True


class ImageCreate(BaseModel):
    """Схема для создания изображения"""
    image_url: str


class ImageResponse(ImageCreate):
    """Схема ответа изображения"""
    id: int
    add_time: datetime

    class Config:
        from_attributes = True


class PassCreate(BaseModel):
    """Схема для создания перевала"""
    beauty_title: Optional[str] = None
    title: str
    other_titles: Optional[str] = None
    connect: Optional[str] = None
    add_time: Optional[str] = None
    user: UserCreate
    coords: CoordsCreate
    difficulty: DifficultyCreate
    images: Optional[List[ImageCreate]] = []


class PassUpdate(BaseModel):
    """Схема для обновления перевала (PATCH)"""
    beauty_title: Optional[str] = None
    title: Optional[str] = None
    other_titles: Optional[str] = None
    connect: Optional[str] = None
    coords: Optional[CoordsCreate] = None
    difficulty: Optional[DifficultyCreate] = None
    images: Optional[List[ImageCreate]] = None


class PassResponse(BaseModel):
    """Схема ответа перевала"""
    id: int
    beauty_title: Optional[str] = None
    title: str
    other_titles: Optional[str] = None
    connect: Optional[str] = None
    add_time: datetime
    status: str
    user: UserResponse
    coords: Optional[List[CoordsResponse]] = []
    difficulty_levels: Optional[List[DifficultyResponse]] = []
    images: Optional[List[ImageResponse]] = []

    class Config:
        from_attributes = True


class PassResponseSimple(BaseModel):
    """Упрощённая схема ответа перевала"""
    id: int
    title: str
    status: str
    add_time: datetime

    class Config:
        from_attributes = True


class SubmitDataResponse(BaseModel):
    """Ответ на POST /submitData"""
    status: int
    message: str
    id: Optional[int] = None


class UpdatePassResponse(BaseModel):
    """Ответ на PATCH /submitData/{id}"""
    state: int
    message: Optional[str] = None
