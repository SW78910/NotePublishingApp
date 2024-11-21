"""This class defines the TransactionConflictError which occurs due to version issues when updating a record."""


class TransactionConflictError(Exception):
    """
    The TransactionConflictError.
    """
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message
