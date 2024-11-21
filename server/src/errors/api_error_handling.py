from functools import wraps
from errors.transaction_conflict_error import TransactionConflictError


def handle_server_errors(f):
    """
    Decorator that wraps a function to handle server errors.

    This decorator catches specific exceptions raised during the execution
    of the decorated function and returns a JSON response with an error message.
    It handles ValueError, KeyError, and any general Exception, each with an
    appropriate error message and HTTP status code.

    - If a ValueError occurs, it returns a "Bad Request" error with a 500 status code.
    - If a KeyError occurs, it returns a "KeyError" message with a 500 status code.
    - For any other Exception, it returns an "Internal Server Error" message with a 500 status code.

    This decorator is intended for use with functions that may encounter
    these errors in a server environment.
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except TransactionConflictError as e:
            return {"Error": "TransactionConflictError", "Message": str(e)}, 409
        except ValueError as e:
            return {"Error": "Bad Request", "Message": str(e)}, 500
        except KeyError as e:
            return {"Error": "KeyError", "Message": str(e)}, 500
        except Exception as e:
            return {"Error": "Internal Server Error", "Message": str(e)}, 500
    return wrapper

