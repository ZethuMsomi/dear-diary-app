# Dear Diary

*A little space that's just yours.*

A lightweight digital diary built with Flask, SQLite, HTML, CSS and JavaScript. Built as the starting point for the WeThinkCode_ Cybersecurity Capstone (secure development and penetration testing). See **SECURITY.md** for what is already secured and what you still need to implement.

## Features

- Register, log in and log out
- Private diary entries (title, date, content): create, edit, delete, search
- Administrator dashboard: user list, totals, enable/disable, promote/demote, delete users

## Project structure

```
app.py            Flask routes and logic
database.py       SQLite connection and schema
create_admin.py   Creates the first administrator
templates/        HTML (Jinja2) templates
static/css/       Stylesheet
static/js/        JavaScript
```

## Install and run

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then set SECRET_KEY
python app.py
```

Open http://127.0.0.1:5000. The database (`dear_diary.db`) is created automatically on first run.

## Create the initial administrator

```bash
python create_admin.py
```

Enter a username, email and password when prompted. Then log in normally and use the **Admin** link in the top bar. Public registration only ever creates regular users.

## Notes

- Set `FLASK_DEBUG=1` in `.env` only for local development.
- If `SECRET_KEY` is not set, a random one is generated on each start (everyone is logged out on restart).
