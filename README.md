# Travel Booking Application

## Setup (local, using virtualenv)
1. git clone <your-repo>
2. cd travel_project
3. python -m venv venv
4. source venv/bin/activate   # (Windows: venv\Scripts\activate)
5. pip install -r requirements.txt

## Requirements
Django==4.x
mysqlclient (if using MySQL)
# Example requirements.txt
django>=4.2
mysqlclient>=2.1  # only if using mysql

## Database
By default project uses SQLite for quick setup.

To use MySQL:
- Create DB `travel_db`
- Update `travel_project/settings.py` DATABASES block (see example)
- Install `mysqlclient` and ensure MySQL dev headers installed.

## Migrations
python manage.py makemigrations
python manage.py migrate

## Create superuser (admin)
python manage.py createsuperuser

## Run
python manage.py runserver
Open http://127.0.0.1:8000/

## Tests
python manage.py test

## Git
git init
git add .
git commit -m "Initial commit - Travel Booking App"
git remote add origin https://github.com/<username>/<repo>.git
git push -u origin main

## Deploy
### PythonAnywhere (recommended simple)
1. Create account at pythonanywhere.com
2. Upload code (via Git clone or UI).
3. Configure virtualenv & install requirements.
4. Configure WSGI to point to `travel_project.wsgi`.
5. Configure static files and database (use MySQL or default SQLite).
6. Reload web app.

### AWS (Elastic Beanstalk)
- Use `eb init` and `eb create` OR Docker + ECS. Configure environment variables, static files bucket and RDS for MySQL.

