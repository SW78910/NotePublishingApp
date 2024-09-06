from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from models.helper_functions.base_dal import BaseDAL
from database import dal


class Block(dal.BASE):

    __tablename__ = 'block'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    parent_uuid = Column(String, nullable=False)
    parent_type = Column(String, nullable=False)
    properties = Column(JSONB, nullable=False)
    children = Column(ARRAY(String), nullable=False)
    deleted = Column(Boolean, default=False)

    # Relationships with Card or Block, but not both at the same time
    card = relationship('Card', foreign_keys=[parent_uuid], back_populates='blocks', viewonly=True)
    parent_block = relationship('Block', foreign_keys=[parent_uuid], remote_side=[uuid], viewonly=True)

    __table_args__ = (
        CheckConstraint(
            "(parent_type = 'card' AND parent_uuid IS NOT NULL) OR (parent_type = 'block' AND parent_uuid IS NOT NULL)",
            name='check_parent_type'),
    )

    def __repr__(self):
        return f"<Block(uuid={self.uuid}, parent={self.parent})>"


class BlockModel(BaseDAL):
    def __init__(self, session):
        super().__init__(session, "block")



