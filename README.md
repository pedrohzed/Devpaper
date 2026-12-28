# DevPaper v1.0.0

**Organize your projects with images and devlogs looking like a newspaper!**

DevPaper is a website that you can tell about your project without boring changelogs, looking like a newspapper. Built with Flask + SQLAlchemy and PostgreSQL (Neon), designed with a newspaper aesthetic. Built as part of Hack Club's [Voyage](https://voyage.hackclub.com).

You can check it out at: [DevPaper](https://the-dev-paper.vercel.app)

---

## Features

### Authentication (`/register`, `/login`, `/logout`)
Account creation and login using by `Flask-Login`, password hashing via `werkzeug.security`, and duplicate email/username protection (`409 Conflict`).

### Project Creation (`/projects/new`)
Full server-side validation for required fields, project category via `DefaultProjectTypes` Enum, URL-safe slugs with regex (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), optional cover image URL protocol check (`http://` / `https://`), and per-user unique slug enforcement.

### User Dashboard (`/dashboard`)
Displays all projects of the current logged user, sorted from newest to oldest (`created_at.desc()`), rendered as cards alongside the `+ Create new project` tile.

### Public Project Page and Create Devlog
Displays Project information and if you are the project owner, you can create Devlogs. Devlogs feature is kinda ugly and I will change the design but It's working, you can create devlogs describing what you've made and putting a picture (optional.

### Newspaper Aesthetic
HTML5 and pure CSS3 (Flexbox and CSS Grid, `Lexend` / `DM Sans` typography, and paper texture background (from a feedback)).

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

| Create project | Preview |
| :---: | :---: |
| <img src="static/img/screenshots/createproject.png" alt="Create project" height="256"> | <img src="static/img/screenshots/testcreatedproject.png" alt="Preview" height="256"> |

---

## Roadmap (Upcoming Reships)

- [x] `Devlog` model and creation flow to post updates inside each project
- [ ] Public newspaper-style project pages (`/@username/slug`)
- [ ] Edit and delete projects/devlogs
- [ ] Code refactor with Flask Blueprints and CSRF protection

---

## Getting started

### Requirements

- Python 3.10+ and pip
- Git

### Installation 

1. Clone the repository and install dependencies:
```bash
git clone https://github.com/pedrohzed/Devpaper.git
cd Devpaper
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

2. Create a `.env` file in the root directory:
```env
SECRET_KEY=your-secret-key-here
# Optional: leave blank to use local SQLite (sqlite:///database.db)
DATABASE_URL=postgresql://user:password@host/dbname?sslmode=require
```

3. Run database migrations and start the server:
```bash
flask --app app db upgrade
python app.py
```

Open the URL printed in the terminal (usually `http://127.0.0.1:5000`).

---

### Demo Account
Want to test DevPaper without registering? Use:
- **Email / Username:** `demo@devpaper.app`
- **Password:** `devpaper123`

## Credits

- **Built by:** Pedro Azevedo ([@pedrohzed](https://github.com/pedrohzed)) for Hack Club's [Voyage](https://voyage.hackclub.com)
- **Fonts:** [Lexend](https://fonts.google.com/specimen/Lexend) and [DM Sans](https://fonts.google.com/specimen/DM+Sans) via Google Fonts.
- **Visual Assets:**
  - Logo & icons: I drew them myself.
  - Demo icon: Magnific
  - Paper texture (`papel.webp`): Unsplash
- **Tutorials & Docs:**
  - [https://youtu.be/8ebIEefhBpM](https://youtu.be/8ebIEefhBpM)
  - [https://youtu.be/fX5WCe3d8WU](https://youtu.be/fX5WCe3d8WU)
  - [https://youtu.be/fd8ox2I9-54](https://youtu.be/fd8ox2I9-54)
  - [https://youtu.be/PTG88SRoo5w](https://youtu.be/PTG88SRoo5w)
  - [https://youtu.be/GdS2nmMxNps](https://youtu.be/GdS2nmMxNps)
  - [https://youtu.be/yP3X4gSUYHM](https://youtu.be/yP3X4gSUYHM)
  - [https://youtu.be/OIxyTyJw2hg](https://youtu.be/OIxyTyJw2hg)
  
- **AI Assistance:** I used AI for debugging and to help me learn Flask, HTML, and CSS, but most of the code was written by me applying what I learned from AI and YouTube tutorials.
