import os
import re

from dotenv import load_dotenv
from flask import Flask, redirect, render_template, request, url_for
from flask.typing import ResponseReturnValue
from flask_login import (
    LoginManager,
    current_user,
    login_required,
    login_user,
    logout_user,
)
from flask_migrate import Migrate
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from db import db
from models import DefaultProjectTypes, Devlog, Project, User

load_dotenv()

app = Flask(__name__)

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
MAX_DEVLOG_TITLE_LENGTH = 100


def is_valid_slug(slug: str) -> bool:
    if not (2 <= len(slug) <= 200):
        return False
    return bool(SLUG_PATTERN.fullmatch(slug))


def get_database_uri() -> str:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///database.db")
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    return database_url


app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "DEV_SECRET_KEY")
app.config["SQLALCHEMY_DATABASE_URI"] = get_database_uri()
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 300,
}

db.init_app(app)
migrate = Migrate(app, db)

lm = LoginManager(app)
lm.login_view = "login"


@lm.user_loader
def user_loader(user_id: str) -> User | None:
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, SQLAlchemyError):
        return None


@app.route("/")
def index() -> ResponseReturnValue:
    return render_template("index.html"), 200


@app.route("/dashboard")
@login_required
def dashboard() -> ResponseReturnValue:
    try:
        projects: list[Project] = (
            db.session.query(Project)
            .filter_by(user_id=current_user.id)
            .order_by(Project.created_at.desc())
            .all()
        )
        return render_template("dashboard.html", user=current_user, projects=projects), 200
    except SQLAlchemyError:
        app.logger.exception("Database error while loading dashboard")
        return "Database error while loading dashboard", 500


@app.route("/login", methods=["GET", "POST"])
def login() -> ResponseReturnValue:
    if request.method == "GET":
        return render_template("login.html"), 200

    try:
        email = request.form.get("emailForm", "").strip().lower()
        password = request.form.get("passwordForm", "")

        if not email or not password:
            return "Email and password are required", 400

        user = db.session.query(User).filter_by(email=email).first()
        if not user or not user.check_password(password):
            return "Incorrect email or password", 401

        login_user(user)
        return redirect(url_for("dashboard"))
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Database error during login")
        return "Database error during login", 500


@app.route("/register", methods=["GET", "POST"])
def register() -> ResponseReturnValue:
    if request.method == "GET":
        return render_template("register.html"), 200

    try:
        name = request.form.get("nameForm", "").strip()
        username = request.form.get("usernameForm", "").strip().lower()
        email = request.form.get("emailForm", "").strip().lower()
        password = request.form.get("passwordForm", "")

        if not username or not name or not email or not password:
            return "All fields are required", 400

        existing_user = (
            db.session.query(User)
            .filter(or_(User.email == email, User.username == username))
            .first()
        )
        if existing_user:
            return "Email or username already registered", 409

        new_user = User(name=name, email=email, username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        return redirect(url_for("dashboard"))
    except IntegrityError:
        db.session.rollback()
        return "Email or username already registered", 409
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Database error while creating account")
        return "Database error during registration", 500


@app.route("/logout")
@login_required
def logout() -> ResponseReturnValue:
    logout_user()
    return redirect(url_for("index"))


@app.route("/projects/new", methods=["GET", "POST"])
@login_required
def create_project() -> ResponseReturnValue:
    if request.method == "GET":
        return render_template("create_project.html", project_types=DefaultProjectTypes), 200

    try:
        title = request.form.get("titleForm", "").strip()
        slug = request.form.get("slugForm", "").strip().lower()
        description = request.form.get("descriptionForm", "").strip()
        project_type = request.form.get("projectTypeForm", "").strip()
        image_url = request.form.get("imgForm", "").strip() or None

        if not title or not slug or not description or not project_type:
            return "Required fields are missing", 400

        try:
            validated_type = DefaultProjectTypes(project_type).value
        except ValueError:
            return "Invalid project type", 400

        if not is_valid_slug(slug):
            return "Invalid slug format", 400

        if image_url and not image_url.startswith(("http://", "https://")):
            return "Image URL must start with http:// or https://", 400

        existing = (
            db.session.query(Project)
            .filter_by(user_id=current_user.id, slug=slug)
            .first()
        )
        if existing:
            return "You already have a Project with this slug", 409

        new_project = Project(
            user_id=current_user.id,
            title=title,
            slug=slug,
            description=description,
            image_url=image_url,
            project_type=validated_type,
        )
        db.session.add(new_project)
        db.session.commit()
        return redirect(url_for("dashboard"))
    except IntegrityError:
        db.session.rollback()
        return "You already have a Project with this slug", 409
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Database error while creating project")
        return "Database error while creating Project", 500


def get_project_by_author_and_slug(
    username: str,
    slug: str,
) -> tuple[User | None, Project | None]:
    author = (
        db.session.query(User)
        .filter_by(username=username.strip().lower())
        .first()
    )
    if author is None:
        return None, None

    project = (
        db.session.query(Project)
        .filter_by(user_id=author.id, slug=slug.strip().lower())
        .first()
    )
    return author, project


@app.route("/@<string:username>/<string:slug>", methods=["GET"])
def project_page(username: str, slug: str) -> ResponseReturnValue:
    try:
        author, project = get_project_by_author_and_slug(username, slug)
        if author is None or project is None:
            return "Project not found", 404

        is_owner = current_user.is_authenticated and current_user.id == project.user_id
        devlogs: list[Devlog] = (
            db.session.query(Devlog)
            .filter_by(project_id=project.id)
            .order_by(Devlog.created_at.desc(), Devlog.id.desc())
            .all()
        )

        return (
            render_template(
                "project_detail.html",
                author=author,
                project=project,
                devlogs=devlogs,
                is_owner=is_owner,
            ),
            200,
        )
    except SQLAlchemyError:
        app.logger.exception("Database error loading /@%s/%s", username, slug)
        return "Database error loading project", 500


@app.route("/@<string:username>/<string:slug>/devlogs/new", methods=["GET", "POST"])
@login_required
def create_devlog(username: str, slug: str) -> ResponseReturnValue:
    try:
        author, project = get_project_by_author_and_slug(username, slug)
        if author is None or project is None:
            return "Project not found", 404

        if current_user.id != project.user_id:
            return "User not authorized", 403

        if request.method == "GET":
            return (
                render_template(
                    "new_devlog.html",
                    author=author,
                    project=project,
                    username=author.username,
                    slug=project.slug,
                ),
                200,
            )

        title = request.form.get("titleForm", "").strip()
        content = request.form.get("contentForm", "").strip()
        image_url = request.form.get("imgForm", "").strip() or None

        if not title or not content:
            return "Title and content are required", 400
        if len(title) > MAX_DEVLOG_TITLE_LENGTH:
            return f"Title must be at most {MAX_DEVLOG_TITLE_LENGTH} characters", 400
        if image_url and not image_url.startswith(("http://", "https://")):
            return "Invalid image URL", 400

        new_devlog = Devlog(
            project_id=project.id,
            title=title,
            content=content,
            image_url=image_url,
        )
        db.session.add(new_devlog)
        db.session.commit()
        return redirect(url_for("project_page", username=author.username, slug=project.slug))
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Database error while creating Devlog")
        return "Database error while creating Devlog", 500


if __name__ == "__main__":
    app.run(debug=True)