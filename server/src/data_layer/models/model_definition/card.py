from sqlalchemy import Column, Integer, String, Index, DateTime, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Card(dal.BASE):
    """
    Defines the card model.
    """
    __tablename__ = 'card'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    version = mapped_column(Integer, default=0)
    children = mapped_column(ARRAY(String))
    parent_uuid = mapped_column(String, ForeignKey('page.uuid'))
    properties = mapped_column(JSONB)
    width = mapped_column(Integer)
    height = mapped_column(Integer)
    x_position = mapped_column(Integer)
    y_position = mapped_column(Integer)
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)
    deleted_by_parent = mapped_column(Boolean, default=False)

    user = relationship("User", back_populates="cards", single_parent=True)
    parent = relationship("Page", foreign_keys=[parent_uuid], back_populates="children_rel")
    children_rel = relationship("Block", back_populates="parent_card", cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_card_user_id_uuid', 'user_id', 'uuid'),
        Index('ix_card_user_id_uuid_deleted', 'user_id', 'uuid', 'deleted'),
    )
