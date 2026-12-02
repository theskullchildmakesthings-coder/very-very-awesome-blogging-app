import os

from dotenv import load_dotenv

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from flask_migrate import Migrate
from flask_login import LoginManager

from .models import Users

load_dotenv()
db = SQLAlchemy()
migrate = Migrate()

engine = create_engine(os.environ.get("SQLALCHEMY_DATABASE_URI"))
# if database migrations despise all life on earth 
# and explain the proportions of their hatred to humans
# python app.py db revision --rev-id <id it's asking for>
# then proceed with migrations
# tldr flask-migrate is haunted

class Base(DeclarativeBase):
    pass

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get('SECRET_KEY'),
        SQLALCHEMY_DATABASE_URI = os.environ.get('SQLALCHEMY_DATABASE_URI'),
        SQLALCHEMY_TRACK_MODIFICATIONS = False,
        SESSION_COOKIE_SECURE = True,
        SESSION_COOKIE_HTTPONLY = True,
        SESSION_COOKIE_SAMESITE = 'Lax'
    )
    login_manager = LoginManager()
    login_manager.login_view = 'auth.login'
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.query(Users).get(int(user_id))

    db.init_app(app)
    migrate.init_app(app, db)

    from . import blog
    app.register_blueprint(blog.bp)

    from . import auth
    app.register_blueprint(auth.bp)

    from . import main
    app.register_blueprint(main.bp)

    with app.app_context():
        db.create_all()
    return app