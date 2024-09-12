from sqlalchemy import Column, Integer, String, ForeignKey, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from database import dal


class Page(dal.BASE):

    __tablename__ = 'page'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    children = Column(ARRAY(String), nullable=False)
    properties = Column(JSONB, nullable=False)
    sub_url = Column(String, nullable=False)
    deleted = Column(Boolean, default=False)



