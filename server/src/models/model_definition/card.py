from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from database import dal


class Card(dal.BASE):

    __tablename__ = 'cards'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    children = Column(ARRAY(String), nullable=False)
    properties = Column(JSONB, nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    x_position = Column(Integer, nullable=False)
    y_position = Column(Integer, nullable=False)
    sub_url = Column(String, nullable=False)
    deleted = Column(Boolean, default=False)




