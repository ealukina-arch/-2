from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, Text, TIMESTAMP
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class User(Base):
    """Модель пользователя"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    fam = Column(String(255), nullable=False)   # Фамилия
    name = Column(String(255), nullable=False)  # Имя
    otc = Column(String(255))                   # Отчество
    phone = Column(String(20), nullable=False)

    # Связь с перевалами
    passes = relationship("Pass", back_populates="user", cascade="all, delete-orphan")


class Pass(Base):
    """Модель перевала"""
    __tablename__ = "passes"

    id = Column(Integer, primary_key=True, index=True)
    beauty_title = Column(String(255))
    title = Column(String(255), nullable=False)
    other_titles = Column(String(255))
    connect = Column(String(255))
    add_time = Column(TIMESTAMP, default=datetime.utcnow)
    status = Column(String(50), default="new")  # new, pending, accepted, rejected
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Связи
    user = relationship("User", back_populates="passes")

    # ВАЖНО: имя back_populates совпадает с pass_ в Coords/DifficultyLevel/Image
    coords = relationship(
        "Coords",
        back_populates="pass_",
        cascade="all, delete-orphan",
    )

    difficulty_levels = relationship(
        "DifficultyLevel",
        back_populates="pass_",
        cascade="all, delete-orphan",
    )

    images = relationship(
        "Image",
        back_populates="pass_",
        cascade="all, delete-orphan",
    )


class Coords(Base):
    """Модель координат"""
    __tablename__ = "coords"

    id = Column(Integer, primary_key=True, index=True)
    pass_id = Column(Integer, ForeignKey("passes.id"), nullable=False)
    latitude = Column(Numeric(10, 8), nullable=False)
    longitude = Column(Numeric(11, 8), nullable=False)
    height = Column(Integer, nullable=False)

    # Имя атрибута pass_ должно совпадать с back_populates в Pass.coords
    pass_ = relationship("Pass", back_populates="coords")


class DifficultyLevel(Base):
    """Модель уровней сложности"""
    __tablename__ = "difficulty_levels"

    id = Column(Integer, primary_key=True, index=True)
    pass_id = Column(Integer, ForeignKey("passes.id"), nullable=False)
    winter = Column(String(50))
    spring = Column(String(50))
    summer = Column(String(50))
    autumn = Column(String(50))

    pass_ = relationship("Pass", back_populates="difficulty_levels")


class Image(Base):
    """Модель фотографии"""
    __tablename__ = "images"

    id = Column(Integer, primary_key=True, index=True)
    pass_id = Column(Integer, ForeignKey("passes.id"), nullable=False)
    image_url = Column(Text, nullable=False)
    add_time = Column(TIMESTAMP, default=datetime.utcnow)

    pass_ = relationship("Pass", back_populates="images")
