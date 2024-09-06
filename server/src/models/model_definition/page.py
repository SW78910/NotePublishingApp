from sqlalchemy import Column, Integer, String, ForeignKey, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from models.helper_functions.base_dal import BaseDAL
from database import dal


class Page(dal.BASE):

    __tablename__ = 'page'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    parent = Column(String, ForeignKey('site.uuid'), nullable=False)  # Assuming parent is the site
    children = Column(ARRAY(String), nullable=False)
    properties = Column(JSONB, nullable=False)
    sub_url = Column(String, nullable=False)
    deleted = Column(Boolean, default=False)

    # Relationship with Site
    site = relationship('Site', back_populates='pages')

    # Relationship with Card
    cards = relationship('Card', back_populates='page')

    def __repr__(self):
        return f"<Page(uuid={self.uuid}, parent={self.parent})>"


class PageModel(BaseDAL):
    def __init__(self, session):
        super().__init__(session, "page")
