# DevPaper v1.0.0

**Organize your projects with images and devlogs looking like a newspaper!**

DevPaper is a project-logging website built with Flask + SQLAlchemy and PostgreSQL (Neon), designed with a newspaper aesthetic. Built as part of Hack Club's [Voyage](https://voyage.hackclub.com).

You can check it out at: [DevPaper](https://the-dev-paper.vercel.app)

---

## Features

### Authentication (`/register`, `/login`, `/logout`)
Account creation and login powered by `Flask-Login`, password hashing via `werkzeug.security`, and duplicate email/username protection (`409 Conflict`).

### Project Creation (`/projects/new`)
Full server-side validation for required fields, project category via `DefaultProjectTypes` Enum, URL-safe slugs with regex (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), optional cover image URL protocol check (`http://` / `https://`), and per-user unique slug enforcement.

### Personal Dashboard (`/dashboard`)
Displays all projects belonging to the logged-in user, sorted from newest to oldest (`created_at.desc()`), rendered as cards alongside the `+ Create new project` tile.

### Newspaper Aesthetic
Semantic HTML5 and pure CSS3 (Flexbox & CSS Grid, `Lexend` / `DM Sans` typography, and paper texture background — no CSS frameworks).

---

## Tech Stack

- **Back-end:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Flask-Migrate, python-dotenv
- **Database:** PostgreSQL (Neon) in production / SQLite locally
- **Front-end:** HTML5, Jinja2, CSS3
- **Deployment:** Vercel

---

## Screenshots

| Landing page | Create account |
| :---: | :---: |
| <img src="static/img/screenshots/landingpage.png" alt="Landing page" height="256"> | <img src="static/img/screenshots/createaccount.png" alt="Create account" height="256"> |

| Login | Dashboard |
| :---: | :---: |
| <img src="static/img/screenshots/login.png" alt="Login" height="256"> | <img src="static/img/screenshots/dashboard.png" alt="Dashboard" height="256"> |

| Create project | Test created project |
| :---: | :---: |
| <img src="static/img/screenshots/createproject.png" alt="Create project" height="256"> | <img src="static/img/screenshots/testcreatedproject.png" alt="Test created project" height="256"> |

---

## Roadmap (Upcoming Reships)

- [ ] `Devlog` model and creation flow to post updates inside each project
- [ ] Public newspaper-style project pages (`/@username/slug`)
- [ ] Edit and delete projects/devlogs
- [ ] Code refactor with Flask Blueprints and CSRF protection
