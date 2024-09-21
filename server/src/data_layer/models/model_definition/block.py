from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Block(dal.BASE):

    __tablename__ = 'block'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True, nullable=False)
    properties = mapped_column(JSONB, nullable=False)
    children = mapped_column(ARRAY(String), nullable=False)
    deleted = mapped_column(Boolean, default=False)

