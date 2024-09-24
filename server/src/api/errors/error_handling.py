from functools import wraps
from flask import jsonify


def handle_auth_errors(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValueError as e:
            return {"error": "Bad Request", "Message": str(e)}, 401
        except KeyError as e:
            return {"Error": "KeyError", "Message": str(e)}, 401
        except Exception as e:
            return {"Error": "Internal Server Error", "Message": str(e)}, 401
    return wrapper


def handle_server_errors(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except ValueError as e:
            return {"error": "Bad Request", "Message": str(e)}, 500
        except KeyError as e:
            return {"Error": "KeyError", "Message": str(e)}, 500
        except Exception as e:
            return {"Error": "Internal Server Error", "Message": str(e)}, 500
    return wrapper
