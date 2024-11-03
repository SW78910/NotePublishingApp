"""This file initiates the application."""
from flask import Flask
from flask_cors import CORS
from flask_restful import Api
from data_layer.database import dal
from api import get_all_views


# Setup App
app = Flask(__name__)
api = Api(app)
cors = CORS(app)

# Setup DB
dal.init_app()


@app.route("/")
def home():
    """
    Sets up the home route.
    """
    return "This is the core server"


for view in get_all_views():
    method_view, view_url, view_name = view
    app.add_url_rule(view_url, view_func=method_view.as_view(view_name))


@app.teardown_appcontext
def teardown_request(*args, **kwargs):
    """
    Expire and remove the session after each request. Means we don't have to close sessions throughout the application.
    """
    dal.session.expire_all()
    dal.session.remove()
    dal.session.close()


if __name__ == "__main__":
    app.run(use_reloader=True, port=5004, threaded=True, debug=True)
