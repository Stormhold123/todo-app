# To-Do List Web App

A multi-user to-do list app. Users sign up, log in, create lists, and add, edit, tick off and delete items. Each user sees only their own data.

## What was built
- Sign up, log in, log out (sessions persist until logout or expiry); signed-out visitors are redirected to the login page
- Lists: create, rename, delete (with a confirmation page), each showing its number of open items
- Items: add, edit, mark done / not done (done items are struck through and moved to the bottom), delete
- Data stored on the server; every query is restricted to the logged-in user, so other users' data returns 404
- Responsive layout for phone and desktop

## Stack and hosting
Python, Django, PostgreSQL (SQLite locally), WhiteNoise, Gunicorn.
Hosted on: Render (web app) with Neon (PostgreSQL database).
Live URL: https://stormhold-todo-app.onrender.com

## Test account
Username: `judge`  Password: `Apexreview@2026`  (has three lists with done and open items)

## Run locally
```
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo        # optional: creates the test account above
python manage.py runserver
```
Open http://127.0.0.1:8000 . Locally the app uses SQLite and debug mode by default.

Run the tests with `python manage.py test`.

## Deployment
Set these environment variables on the host (see `.env.example`; never commit real values):
- `SECRET_KEY`: a long random string
- `DEBUG`: `False`
- `DATABASE_URL`: your hosted PostgreSQL connection string

Build command: `./build.sh`  Start command: `gunicorn config.wsgi`

## Known issues
- The app runs on a free Render instance, so the first page load after a period of inactivity can take about 50 seconds while the server wakes up.
