from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from server.src.models.base_dal import BaseDAL


class CardModel(BaseDAL):

    __tablename__ = 'cards'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    type = Column(String, nullable=False)
    parent = Column(String, ForeignKey('page.uuid'))  # Assuming parent is the page
    children = Column(ARRAY(String))
    properties = Column(ARRAY(JSONB))  # Array of JSONB objects
    width = Column(Integer)
    height = Column(Integer)
    x_position = Column(Integer)
    y_position = Column(Integer)
    in_trash = Column(Boolean, default=False)
    sub_url = Column(String)

    # Relationship with Page
    page = relationship('Page', back_populates='cards')

    # Relationship with Block
    blocks = relationship('Block', back_populates='card')

    def __repr__(self):
        return f"<Card(uuid={self.uuid}, parent={self.parent})>"

