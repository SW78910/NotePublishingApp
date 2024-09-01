from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from server.src.models.base_dal import BaseDAL


class BlockModel(BaseDAL):

    __tablename__ = 'block'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    parent = Column(String, ForeignKey('cards.uuid'))  # Assuming parent is the card
    type = Column(String, nullable=False)
    children = Column(ARRAY(String))
    properties = Column(ARRAY(JSONB))  # Array of JSONB objects
    in_trash = Column(Boolean, default=False)

    # Relationship with Card
    card = relationship('Card', back_populates='blocks')

    def __repr__(self):
        return f"<Block(uuid={self.uuid}, parent={self.parent})>"
