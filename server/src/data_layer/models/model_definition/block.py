from sqlalchemy import Column, Integer, String, ARRAY, DateTime, Boolean, Index, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship, mapped_column
from data_layer.database import dal


class Block(dal.BASE):
    """
    Defines the block model. Can either have a 'parent_block_uuid' or 'parent_card_uuid' - but not both.
    """
    __tablename__ = 'block'

    id = mapped_column(Integer, primary_key=True)
    uuid = mapped_column(String, unique=True)
    version = mapped_column(Integer, default=0)
    user_id = mapped_column(Integer, ForeignKey("user.id"))
    properties = mapped_column(JSONB)
    children = mapped_column(ARRAY(String))

    # Parent UUID fields for either a Card or another Block
    parent_block_uuid = mapped_column(String, ForeignKey("block.uuid"), nullable=True)
    parent_card_uuid = mapped_column(String, ForeignKey("card.uuid"), nullable=True)

    # Fields for managing deletion
    deleted = mapped_column(Boolean, default=False)
    deleted_at = mapped_column(DateTime(timezone=True), nullable=True, default=None)
    deleted_by_parent = mapped_column(Boolean, default=False)

    # Relationships
    user = relationship("User", back_populates="blocks", single_parent=True)
    parent_block = relationship("Block", foreign_keys=[parent_block_uuid], remote_side="Block.uuid",
                                back_populates="children_rel")
    parent_card = relationship("Card", foreign_keys=[parent_card_uuid], back_populates="children_rel")
    children_rel = relationship("Block", back_populates="parent_block", cascade="all, delete-orphan")

    # Constraint to ensure only one parent field is set
    __table_args__ = (
        Index('ix_block_user_id_uuid', 'user_id', 'uuid'),
        Index('ix_block_user_id_uuid_deleted', 'user_id', 'uuid', 'deleted'),
        CheckConstraint(
            "(parent_block_uuid IS NOT NULL AND parent_card_uuid IS NULL) OR "
            "(parent_block_uuid IS NULL AND parent_card_uuid IS NOT NULL)",
            name="check_one_parent_only"
        ),
    )
