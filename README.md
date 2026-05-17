# Online Quiz System

A professional full stack online quiz platform built with Flask, SQLite, Bootstrap 5, and modern responsive UI patterns.

## Features

- User registration, login, password hashing, role-based access.
- Student dashboard with quiz list, timer, analytics, history, leaderboard.
- Admin panel for quiz management, question authoring, user management, reports.
- AJAX quiz saving, countdown timer, responsive design, chart analytics.
- SQLite database with Flask-Migrate and seed data support.

## Installation

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Initialize the database:

```bash
python -m flask db init
python -m flask db migrate -m "Initial migration"
python -m flask db upgrade
python -m flask seed
```

4. Run the application:

```bash
python run.py
```

5. Open http://127.0.0.1:5000

## Project Structure

- `app/` - Flask app package
- `app/models/` - SQLAlchemy models
- `app/routes/` - Flask blueprints
- `app/templates/` - Jinja2 templates
- `app/static/` - CSS, JS, images
- `instance/site.db` - SQLite database file
- `migrations/` - Alembic migration scripts

## Notes

- Default admin login is created by the `seed` command.
- Use environment variables to override `SECRET_KEY` and `DATABASE_URL`.
