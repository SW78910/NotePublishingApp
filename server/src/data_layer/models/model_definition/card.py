from sqlalchemy import Column, Integer, String, Index, DateTime, ARRAY, Boolean, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Card(dal.BASE):

    __tablename__ = 'card'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    children = mapped_column(ARRAY(String))
    properties = mapped_column(JSONB)
    width = mapped_column(Integer)
    height = mapped_column(Integer)
    x_position = mapped_column(Integer)
    y_position = mapped_column(Integer)
    sub_url = mapped_column(String)
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)

    user = relationship("User", back_populates="cards", single_parent=True)

    __table_args__ = (
        Index('ix_card_uuid', 'uuid'),
        Index('ix_card_user_id', 'user_id'),
    )


