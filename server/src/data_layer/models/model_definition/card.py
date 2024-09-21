from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Card(dal.BASE):

    __tablename__ = 'cards'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True, nullable=False)
    children = mapped_column(ARRAY(String), nullable=False)
    properties = mapped_column(JSONB, nullable=False)
    width = mapped_column(Integer, nullable=False)
    height = mapped_column(Integer, nullable=False)
    x_position = mapped_column(Integer, nullable=False)
    y_position = mapped_column(Integer, nullable=False)
    sub_url = mapped_column(String, nullable=False)
    deleted = mapped_column(Boolean, default=False)




