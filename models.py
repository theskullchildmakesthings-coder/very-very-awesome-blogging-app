import os
from dotenv import load_dotenv
from functools import wraps
import datetime

from flask import (
    Flask, flash, redirect, url_for
)
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, current_user

from sqlalchemy import (
    create_engine, MetaData,
    String, DateTime, func, ForeignKey,
    Column, Table)
from sqlalchemy.orm import (
    mapped_column, Mapped, DeclarativeBase, 
    relationship, sessionmaker
)
from sqlalchemy.types import JSON

from typing import List
#from . import db

load_dotenv()
engine = create_engine(os.environ.get("SQLALCHEMY_DATABASE_URI"))
class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s"
        })


db = SQLAlchemy(model_class=Base)
# explainations
# relationships require ids, fks??? who tf cares vro lmao
# children are in list, inside [List["child name column"]]
# back_populates means hierarchy level, parent/chidl
# listen to second annotated example in One To Many for
# bidirectional relationships

meta = MetaData()

#association_table = Table(
#    "association_table",
#    Base.metadata,
#    Column("left_id", ForeignKey("species_table.id")),
#    Column("right_id", ForeignKey("posts_table.id")),
#)

class Users(db.Model, UserMixin):
    __tablename__ = "user_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    # public_id: Mapped[str] = mapped_column(unique=True)
    username: Mapped[str] = mapped_column()
    bio: Mapped[str] = mapped_column(nullable=True)
    email: Mapped[str] = mapped_column()
    password: Mapped[str] = mapped_column()
    created_At: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    posts_created: Mapped[List["Posts"]] = relationship(back_populates="author")

    role: Mapped[str] = mapped_column(default='user')

    def has_role(self, role):
        return self.role == role
    def is_admin(self):
        return self.role == 'admin'

def role_required(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.has_role(role):
                flash('Insufficient permissions')
                return redirect(url_for('main.index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

    # posts_created: Mapped[List["Posts"]] = relationship(back_populates="parent")
class Species(db.Model):
    __tablename__ = "species_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)

    posts: Mapped[List["Posts"]] = relationship(back_populates="species")

class Posts(db.Model):
    __tablename__ = "posts_table"
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(nullable=False)
    content: Mapped[str] = mapped_column(nullable=False)
    tags: Mapped[List] = mapped_column(JSON, default=list)

    created_At: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    modified_At: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    # parent
    author_id: Mapped[int] = mapped_column(ForeignKey("user_table.id"))
    author: Mapped["Users"] = relationship(back_populates="posts_created")

    # child
    # species_id: Mapped[int] = mapped_column(ForeignKey("species_table.id"))
    species_id: Mapped[int] = mapped_column(ForeignKey("species_table.id"))
    species: Mapped["Species"] = relationship(back_populates="posts")

Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


# if foreign keys start complaining about sum dependencies do this
# import __init__ + necessary dependencies from models (engine, desired models)
# <table>.__table__.drop(engine), ya done!!!
