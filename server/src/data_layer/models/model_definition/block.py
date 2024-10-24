from sqlalchemy import Column, Integer, String, ARRAY, DateTime, Boolean, Index, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Block(dal.BASE):

    __tablename__ = 'block'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    properties = mapped_column(JSONB)
    children = mapped_column(ARRAY(String))
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    user = relationship("User", back_populates="blocks", single_parent=True)

    __table_args__ = (
        Index('ix_block_uuid', 'uuid'),
        Index('ix_block_user_id', 'user_id'),
    )
