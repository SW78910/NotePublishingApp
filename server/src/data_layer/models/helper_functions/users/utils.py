"""Defines util methods for users."""
from sqlalchemy.exc import SQLAlchemyError


class UserTransactionMixin:
    """
    This class represents the mixin we use for db transaction based methods.
    """
    def commit_or_rollback(self):
        """
        Attempts to commit changes to the session, and rolls back if an error occurs.
        """
        try:
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise ValueError(f"Database error: {str(e)}")