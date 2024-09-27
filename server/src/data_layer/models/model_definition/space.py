from sqlalchemy import Column, Integer, String, ARRAY, Boolean, ForeignKey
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

    user = relationship("User", back_populates="spaces", single_parent=True)

