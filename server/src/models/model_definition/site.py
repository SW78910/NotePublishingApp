from sqlalchemy import Column, Integer, String, ARRAY, Boolean
from sqlalchemy.orm import relationship
from database import dal


class Site(dal.BASE):

    __tablename__ = 'site'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    user_id = Column(String, nullable=False)
    children = Column(ARRAY(String), nullable=False)
    private_url = Column(String, nullable=False)
    public_url = Column(String, nullable=False)
    deleted = Column(Boolean, default=False)


