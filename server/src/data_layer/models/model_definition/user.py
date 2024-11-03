from sqlalchemy import Column, Integer, String, Index, ARRAY, Boolean, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from data_layer.database import dal


class User(dal.BASE):
    """
    Defines the user model. Note that if a user is deleted, all their components are also deleted.
    """

    __tablename__ = 'user'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    name = mapped_column(String)
    email = mapped_column(String, unique=True)
    password = mapped_column(String)
    confirmed = mapped_column(Boolean, default=False)
    deleted = mapped_column(Boolean, default=False)

    site = relationship("Site", back_populates="user", uselist=False, cascade="all, delete-orphan")
    spaces = relationship("Space", back_populates="user", cascade="all, delete-orphan")
    pages = relationship("Page", back_populates="user", cascade="all, delete-orphan")
    cards = relationship("Card", back_populates="user", cascade="all, delete-orphan")
    blocks = relationship("Block", back_populates="user", cascade="all, delete-orphan")
