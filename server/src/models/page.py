from sqlalchemy import Column, Integer, String, ForeignKey, ARRAY, Boolean
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from server.src.models.base_dal import BaseDAL


class PageModel(BaseDAL):

    __tablename__ = 'page'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    parent = Column(String, ForeignKey('site.uuid'))  # Assuming parent is the site
    children = Column(ARRAY(String))
    properties = Column(ARRAY(JSONB))  # Array of JSONB objects
    in_trash = Column(Boolean, default=False)
    sub_url = Column(String)

    # Relationship with Site
    site = relationship('Site', back_populates='pages')

    # Relationship with Card
    cards = relationship('Card', back_populates='page')

    def __repr__(self):
        return f"<Page(uuid={self.uuid}, parent={self.parent})>"
