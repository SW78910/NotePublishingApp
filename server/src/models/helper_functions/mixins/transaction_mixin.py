from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import load_only


class TransactionMixin:
    def commit_or_rollback(self):
        try:
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise ValueError(f"Database error: {str(e)}")