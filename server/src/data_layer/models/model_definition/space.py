from sqlalchemy import Column, Integer, String, Index, ARRAY, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.database import dal


class Space(dal.BASE):
    """
    Defines the space model.
    """

    __tablename__ = 'space'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    version = mapped_column(Integer, default=0)
    children = mapped_column(ARRAY(String))
    parent_uuid = mapped_column(String, ForeignKey('site.uuid'))
    properties = mapped_column(JSONB)
    active = mapped_column(Boolean, default=False)
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)
    deleted_by_parent = mapped_column(Boolean, default=False)

    user = relationship("User", back_populates="spaces", single_parent=True)
    parent = relationship("Site", foreign_keys=[parent_uuid], back_populates="children_rel")
    children_rel = relationship("Page", back_populates="parent", cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_space_user_id_uuid', 'user_id', 'uuid'),
        Index('ix_space_user_id_uuid_deleted', 'user_id', 'uuid', 'deleted'),
    )
