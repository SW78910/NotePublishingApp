from flask import Flask
from flask_cors import CORS
from flask_restful import Api
import json
import requests

# from api import get_all_views
# from database import dal


# define the flask app configurations
app = Flask(__name__)
api = Api(app)
cors = CORS(app)


@app.route("/")
def home():
    return "This is the admin server"


# for view in get_all_views():
#     api_object, view_url = view
#     api.add_resource(api_object, view_url)


# @app.teardown_appcontext
# def teardown_request(*args, **kwargs):
#     "Expire and remove the session after each request"
#     dal.session.expire_all()
#     dal.session.remove()
#     dal.session.close()


if __name__ == "__main__":
    app.run(use_reloader=True, port=5004, threaded=True)
