from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from .base_dal import BaseDAL
from database import dal
from schemas.properties import BlockMapping
from record_map.record_map import RecordMap
from typing import Dict, Any


class Block(dal.BASE):

    __tablename__ = 'block'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    parent = Column(String, ForeignKey('cards.uuid'), nullable=False)  # Assuming parent is the card
    properties = Column(JSONB, nullable=False)
    children = Column(ARRAY(String), nullable=False)
    deleted = Column(Boolean, default=False)

    # Relationship with Card
    card = relationship('Card', back_populates='blocks')

    def __repr__(self):
        return f"<Block(uuid={self.uuid}, parent={self.parent})>"


class BlockModel(BaseDAL):
    def __init__(self, session):
        super().__init__(session, Block)



