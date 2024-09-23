from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Site(dal.BASE):

    __tablename__ = 'site'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("users.id"), unique=True)
    children = mapped_column(ARRAY(String))
    private_url = mapped_column(String, unique=True)
    public_url = mapped_column(String, unique=True)
    deleted = mapped_column(Boolean, default=False)

    user = relationship("User", back_populates="site", single_parent=True)

