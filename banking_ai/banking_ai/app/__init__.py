from flask import Flask
from .database import init_db


def create_app(db_path="bank.db"):
    app = Flask(__name__)
    app.config["DB_PATH"] = db_path
    init_db(db_path)

    from .routes import bp
    app.register_blueprint(bp)
    return app
