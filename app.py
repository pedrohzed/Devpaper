from flask import Flask, render_template, redirect, request, url_for
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from dotenv import load_dotenv
from models import User, Project, DefaultProjectTypes, Devlog
from db import db
import os
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from flask_migrate import Migrate
load_dotenv()
import re

app = Flask(__name__)

SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

def is_valid_slug(slug: str) -> bool:
    if not (2 <= len(slug) <= 200):
        return False
    return bool(SLUG_PATTERN.fullmatch(slug))

def get_database_uri() -> str:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///database.db")
    if database_url.startswith("postgres://"):
        database_url = database_url.replace("postgres://", "postgresql://", 1)
    return database_url

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', "DEV_SECRET_KEY")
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
def user_loader(user_id):
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, SQLAlchemyError):
        return None

@app.route("/")
def index():
    return render_template("index.html"), 200

@app.route("/dashboard")
@login_required
def dashboard():
    try:
        projects: list[Project] = (db.session.query(Project).filter_by(user_id=current_user.id).order_by(Project.created_at.desc()).all())
        return render_template("dashboard.html", user=current_user, projects=projects), 200
    except SQLAlchemyError:
        app.logger.exception("Database error while loading dashboard")
        return "Database error while loading dashboard", 500
        
@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'GET':
        return render_template("login.html"), 200
    try:
        email = request.form.get("emailForm", "").strip().lower()
        password = request.form.get("passwordForm", "")

        if not email or not password:
            return "Email and password are required", 400
        
        user =db.session.query(User).filter_by(email=email).first()
        if not user or not user.check_password(password):
            return "Incorrect email or password", 401
        
        login_user(user)
        return redirect(url_for('dashboard'))
        
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("database error while login account")
        return "Database error during login", 500
    
        
@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'GET':
        return render_template('register.html'), 200
    
    try:
        name = request.form.get("nameForm", "").strip()
        username = request.form.get("usernameForm", "").strip().lower()
        email = request.form.get("emailForm", "").strip().lower()
        password = request.form.get("passwordForm", "")
        
        if not username or not name or not email or not password:
            return "All fields are required", 400
        
        existing_user = db.session.query(User).filter(or_(User.email==email, User.username==username)).first()
        if existing_user:
            return "Email or username already registered", 409

        new_user = User(name = name, email = email, username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        
        return redirect(url_for('dashboard'))
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("database error while creating account")
        return "Database error during registration", 500
@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("index"))

@app.route("/projects/new", methods=["GET","POST"])
@login_required
def create_project():
    if request.method == "GET":
        return render_template("create_project.html", project_types=DefaultProjectTypes),200
    try:
        title = request.form.get("titleForm","").strip()
        slug = request.form.get("slugForm", "").strip().lower()
        description = request.form.get("descriptionForm", "").strip()
        project_type = request.form.get("projectTypeForm", "").strip()
        image_url = request.form.get("imgForm", "").strip() or None
        
        if not title or not slug or not description or not project_type:
                return "Required fields are missing", 400
                
        try:
            validate_type = DefaultProjectTypes(project_type).value
        except ValueError:
            return "Invalid project type", 400
        
        if not is_valid_slug(slug):
            return "Invalid slug format", 400
        
        if image_url and not image_url.startswith(("http://","https://")):
            return "image must starts with http:// or https://", 400
        
        existing = db.session.query(Project).filter_by(user_id=current_user.id,slug=slug,).first()
        
        if existing:
            return "You already have a Project with this slug", 409
        
        new_project = Project(
            user_id=current_user.id,
            title=title,
            slug=slug,
            description=description,
            image_url=image_url,
            project_type=validate_type,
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

def get_project_by_author_and_slug(username:str,slug:str):
    author = User.query.filter_by(username=username.strip().lower()).first()
    if author is None:
        return None, None
    
    project = Project.query.filter_by(user_id=author.id,slug=slug.strip().lower()).first()
    return author, project

@app.route("/@<string:username>/<string:slug>", methods=["GET"])
def project_page(username: str, slug:str):
    try:
        author, project = get_project_by_author_and_slug(username, slug)
        if author is None or project is None:
            return "Project not found", 404
        
        is_owner = current_user.is_authenticated and current_user.id == project.author.id
        devlogs = project.devlogs
        
        return render_template("project_detail.html",author=author, project=project, devlogs=devlogs, is_owner=is_owner,), 200
    except SQLAlchemyError as exc:
        app.logger.exception("Database error loading /@%s/%s: %s", username, slug, exc)
        return "Database error loading project", 500
    
@app.route("/@<string:username>/<string:slug>/devlogs/new", methods=["GET", "POST"])
@login_required
def create_devlog(username: str,slug:str):
    try:
        author,project = get_project_by_author_and_slug(username, slug)
        if author is None or project is None:
            return "Project not found", 404
        
        if current_user.id != project.user_id:
            return "User not authorized", 403
        
        if request.method == "GET":
            return render_template("new_devlog.html", author=author, project=project), 200
        
        elif request.method == "POST":
            title = request.form.get("titleForm", "").strip()
            content = request.form.get("contentForm", "").strip()
            image_url = request.form.get("imgForm", "").strip() or None
            
            if not title or not content:
                return "Missing title or content", 400
            if len(title) > 150:
                return "Title must be at most 150", 400
            if image_url and not image_url.startswith(("http://","https://")):
                return "Invalid image URL", 400
            
            new_devlog = Devlog(project_id=project.id,title=title,content=content,image_url=image_url)
            db.session.add(new_devlog)
            db.session.commit()
            return redirect(url_for("project_page", username=author.username,slug=project.slug))
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Database error while creating Devlog")
        return "Database error while creating Devlog", 500

    
if __name__ == "__main__":
    app.run(debug=True)