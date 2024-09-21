from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from data_layer.database import dal


class User(dal.BASE):

    __tablename__ = 'users'
    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    email = mapped_column(String, unique=True)
    password = mapped_column(String)
    confirmed = mapped_column(Boolean)
    deleted = mapped_column(Boolean, default=False)

    site = relationship("Site", back_populates="user", uselist=False)

    def to_dict(self):
        return {c.name: getattr(self, c.name)
                for c in self.__table__.columns
                if c.name != 'password'}