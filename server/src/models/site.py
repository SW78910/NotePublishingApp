from sqlalchemy import Column, Integer, String, ARRAY, Boolean
from sqlalchemy.orm import relationship
from server.src.models.base_dal import BaseDAL


class SiteModel(BaseDAL):

    __tablename__ = 'site'

    id = Column(Integer, primary_key=True)
    uuid = Column(String, unique=True, nullable=False)
    user_id = Column(String, nullable=False)
    children = Column(ARRAY(String))
    private_url = Column(String)
    public_url = Column(String)
    deleted = Column(Boolean, default=False)

    # Relationship with Page
    pages = relationship('Page', back_populates='site')

    def __repr__(self):
        return f"<Site(uuid={self.uuid}, user_id={self.user_id})>"
