from sqlalchemy import Column, Integer, Index, DateTime, String, ForeignKey, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Page(dal.BASE):

    __tablename__ = 'page'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    children = mapped_column(ARRAY(String))
    properties = mapped_column(JSONB)
    sub_url = mapped_column(String)
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    user = relationship("User", back_populates="pages", single_parent=True)

    __table_args__ = (
        Index('ix_page_uuid', 'uuid'),
        Index('ix_page_user_id', 'user_id'),
    )


