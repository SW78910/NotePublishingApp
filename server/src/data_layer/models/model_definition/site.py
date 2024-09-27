from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.orm import relationship, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.database import dal


class Site(dal.BASE):

    __tablename__ = 'site'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"), unique=True)
    children = mapped_column(ARRAY(String))
    private_url = mapped_column(String, unique=True)
    public_url = mapped_column(String, unique=True)
    properties = mapped_column(JSONB)

    user = relationship("User", back_populates="site", single_parent=True)

