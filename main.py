import os

from flask import (
    Flask, Blueprint, 
    request, redirect, 
    jsonify, url_for,
    render_template
)
from . import db
from . models import Posts#, db

bp = Blueprint('main', __name__)

@bp.route("/")
def index():
    posts = db.session.query(Posts).all()
    
    return render_template("index.html", posts=posts)

#@bp.route("/", methods=["POST", "GET"])
#def index_delete_post():
#    if request.method == "POST":
#        post = db.session.query(Posts).filter_by(postsquery)
#    return "lol"