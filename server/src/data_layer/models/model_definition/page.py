from sqlalchemy import Column, Integer, Index, DateTime, String, ForeignKey, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Page(dal.BASE):
    """
    Defines the page model.
    """

    __tablename__ = 'page'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    version = mapped_column(Integer, default=0)
    children = mapped_column(ARRAY(String))
    parent_uuid = mapped_column(String, ForeignKey('space.uuid'))
    properties = mapped_column(JSONB)
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)
    deleted_by_parent = mapped_column(Boolean, default=False)

    user = relationship("User", back_populates="pages", single_parent=True)
    parent = relationship("Space", foreign_keys=[parent_uuid], back_populates="children_rel")
    children_rel = relationship("Card", back_populates="parent", cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_page_user_id_uuid', 'user_id', 'uuid'),
        Index('ix_page_user_id_uuid_deleted', 'user_id', 'uuid', 'deleted'),
    )


