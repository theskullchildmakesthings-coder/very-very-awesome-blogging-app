import os

from flask import (
    Flask, Blueprint, flash,
    request, redirect, 
    jsonify, url_for,
    render_template
)
from flask_wtf import FlaskForm
from flask_login import current_user, login_required

from . import db
from . models import Posts, Species, Users

from wtforms import StringField 
from wtforms.validators import DataRequired

bp = Blueprint('blog', __name__, url_prefix='/blog')

@bp.route("/create")
def create_form():
    # ts def has to be a json
    return render_template("blog/blog_create.html")

@bp.route("/create", methods=["GET", "POST"])
@login_required
def create_form_post():
    if request.method == "POST":
        data = request.get_json()

        missing_fields = [
            field for field in ("title", "content") if not data.get(field)
        ]
        if missing_fields:
            flash("bruh 404")
        else:
            species_name = data["category"]
            species = db.session.query(Species).filter_by(name=species_name).first()
            if species is None:
                species = Species(name=species_name)
                db.session.add(species)
                db.session.commit()

            new_post = Posts(
                title = data["title"],
                content = data["content"],
                species = species,
                tags = data["tags"],
                author = current_user
            )
            db.session.add(new_post)
            db.session.commit()
            flash("yay")
        return redirect(url_for("main.index"))

@bp.route("/profile")
def profile():
    user = db.session.query(Users).filter_by(username=current_user.username).first()
    posts = user.posts_created

    return render_template('blog/profile.html', name=current_user.username, posts=posts, id=current_user.id)

@bp.route("/profile/<int:id>/delete/<string:target>", methods=["POST", "GET"])
def delete_post(id, target):
    url = target
    post_id = id
    post = db.session.query(Posts).filter_by(id=post_id).first()
    db.session.delete(post)
    db.session.commit()
    return redirect(url_for(target))


@bp.route("/profile/<int:id>/edit/<string:target>")
def edit_post(id, target):
    post = db.session.query(Posts).filter_by(id=id).first()
    return render_template("blog/blog_edit.html", post=post, target=target)

@bp.route("/profile/<int:id>/edit/<string:target>", methods=["POST", "GET"])
def edit_post_post(id, target):
    data = request.get_json()
    ids = id
    if request.method == "POST":
        species_name = data["category"]
        missing_fields = [
            field for field in ("title", "content") if not data.get(field)
        ]
        if missing_fields:
            flash("bruh 404")
        else:
            species = db.session.query(Species).filter_by(name=species_name).first()
            if species is None:
                species = Species(name=species_name)
                db.session.add(species)
                db.session.commit()

        post = db.session.query(Posts).filter_by(id=id).first()
        post.title = data["title"]
        post.content = data["content"]
        post.tags = data["tags"]
        post.species = db.session.query(Species).filter_by(name=species_name).first()

        db.session.commit()
        return redirect(url_for(target))
