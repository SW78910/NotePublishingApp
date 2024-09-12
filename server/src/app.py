from flask import Flask
from flask_cors import CORS
from flask_restful import Api
from flask_migrate import Migrate, upgrade
from database import dal
from config import Config
from models.model_definition import Block, Card, Page, Site
# from api import get_all_views


# Setup App
app = Flask(__name__)
app.config.from_object(Config)
api = Api(app)
cors = CORS(app)

# Setup DB
dal.init_app(app)
migrate = Migrate(app, dal.BASE)

# Add dal to app.extensions so it can be accessed in migrations/env.py
app.extensions['migrate'].dal = dal


@app.route("/")
def home():
    return "This is the admin server"

# for view in get_all_views():
#     api_object, view_url = view
#     api.add_resource(api_object, view_url)


@app.teardown_appcontext
def teardown_request(*args, **kwargs):
    """Expire and remove the session after each request"""
    dal.session.expire_all()
    dal.session.remove()
    dal.session.close()


if __name__ == "__main__":
    with app.app_context():
        dal.create_all()
        upgrade()
    app.run(use_reloader=True, port=5004, threaded=True)
