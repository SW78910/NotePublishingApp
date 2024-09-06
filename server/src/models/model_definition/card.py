from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from models.helper_functions.base_dal import BaseDAL
from database import dal


class Card(dal.BASE):

    __tablename__ = 'cards'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    parent = Column(String, ForeignKey('page.uuid'), nullable=False)  # Assuming parent is the page
    children = Column(ARRAY(String), nullable=False)
    properties = Column(JSONB, nullable=False)
    width = Column(Integer, nullable=False)
    height = Column(Integer, nullable=False)
    x_position = Column(Integer, nullable=False)
    y_position = Column(Integer, nullable=False)
    sub_url = Column(String, nullable=False)
    deleted = Column(Boolean, default=False)

    # Relationship with Page
    page = relationship('Page', back_populates='cards')

    # Relationship with Block
    blocks = relationship('Block', back_populates='card')

    def __repr__(self):
        return f"<Card(uuid={self.uuid}, parent={self.parent})>"


class CardModel(BaseDAL):
    def __init__(self, session):
        super().__init__(session, "card")

