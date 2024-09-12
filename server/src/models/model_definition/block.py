from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from database import dal


class Block(dal.BASE):

    __tablename__ = 'block'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    properties = Column(JSONB, nullable=False)
    children = Column(ARRAY(String), nullable=False)
    deleted = Column(Boolean, default=False)

