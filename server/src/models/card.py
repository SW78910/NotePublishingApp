from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from .base_dal import BaseDAL
from database import dal


class Card(dal.BASE):

    __tablename__ = 'cards'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    type = Column(String, nullable=False)
    parent = Column(String, ForeignKey('page.uuid'))  # Assuming parent is the page
    children = Column(ARRAY(String))
    properties = Column(JSONB)
    width = Column(Integer)
    height = Column(Integer)
    x_position = Column(Integer)
    y_position = Column(Integer)
    sub_url = Column(String)
    deleted = Column(Boolean, default=False)

    # Relationship with Page
    page = relationship('Page', back_populates='cards')

    # Relationship with Block
    blocks = relationship('Block', back_populates='card')

    def __repr__(self):
        return f"<Card(uuid={self.uuid}, parent={self.parent})>"


class CardModel(BaseDAL):
    def __init__(self, session):
        super().__init__(session, Card)

