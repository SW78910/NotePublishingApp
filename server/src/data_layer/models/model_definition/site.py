from sqlalchemy import Column, Integer, String, Index, ARRAY, ForeignKey
from sqlalchemy.orm import relationship, mapped_column
from sqlalchemy.dialects.postgresql import JSONB
from data_layer.database import dal


class Site(dal.BASE):
    """
    Defines the site model.
    """

    __tablename__ = 'site'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    user_id = mapped_column(Integer, ForeignKey("user.id"), unique=True)
    version = mapped_column(Integer, default=0)
    children = mapped_column(ARRAY(String))
    private_url = mapped_column(String, unique=True)
    public_url = mapped_column(String, unique=True)
    properties = mapped_column(JSONB)

    user = relationship("User", back_populates="site", single_parent=True)
    children_rel = relationship("Space", back_populates="parent", cascade="all, delete-orphan")

    __table_args__ = (
        Index('ix_site_user_id_uuid', 'user_id', 'uuid'),
    )
