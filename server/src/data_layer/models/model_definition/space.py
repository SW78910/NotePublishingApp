from sqlalchemy import Column, Integer, String, Index, ARRAY, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.database import dal


class Space(dal.BASE):

    __tablename__ = 'space'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    children = mapped_column(ARRAY(String))
    properties = mapped_column(JSONB)
    sub_url = mapped_column(String)
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    user = relationship("User", back_populates="spaces", single_parent=True)

    __table_args__ = (
        Index('ix_space_uuid', 'uuid'),
        Index('ix_space_user_id', 'user_id'),
    )
