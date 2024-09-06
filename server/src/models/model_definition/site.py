from sqlalchemy import Column, Integer, String, ARRAY, Boolean
from sqlalchemy.orm import relationship
from models.helper_functions.base_dal import BaseDAL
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

    # Relationship with Page
    pages = relationship('Page', back_populates='site')

    def __repr__(self):
        return f"<Site(uuid={self.uuid}, user_id={self.user_id})>"


class SiteModel(BaseDAL):
    def __init__(self, session):
        super().__init__(session, "site")
