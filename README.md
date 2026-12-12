# TaskFlow — Task Management Application

A responsive full-stack task manager built with HTML, CSS, JavaScript, Python Flask and MySQL.

## Features
- User registration, login and logout
- Password hashing
- User-specific task access
- Create, view, update and delete tasks
- Task status: Pending, In Progress and Completed
- Optional due dates
- Responsive desktop and mobile layout

## 1. Requirements
- Python 3.10+
- MySQL Server
- VS Code (recommended)

## 2. Open the project
Extract the ZIP file and open the `Task_Management_System` folder in VS Code.

## 3. Create and activate a virtual environment

Windows:
```bash
python -m venv venv
venv\Scripts\activate
```

## 4. Install packages
```bash
pip install -r requirements.txt
```

## 5. Create the database
Open MySQL Workbench, open `schema.sql`, and execute the entire script. It creates the `task_manager` database and its tables.

## 6. Configure database connection
Copy `.env.example` to a new file named `.env` and enter your MySQL username and password.

Install python-dotenv if you want Flask to load `.env` automatically:
```bash
pip install python-dotenv
```
Then add `from dotenv import load_dotenv` and `load_dotenv()` near the top of `app.py`, before reading environment variables.

Alternatively, set the environment variables in the terminal before running the app.

## 7. Run the application
```bash
python app.py
```
Open http://127.0.0.1:5000 in your browser.

## 8. GitHub
Create a new empty GitHub repository named `Task_Management_System`, then run:
```bash
git init
git add .
git commit -m "Build task management application"
git branch -M main
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

## Deployment notes
For Render, use `gunicorn app:app` as the start command. Add `SECRET_KEY`, `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` as environment variables. Use a hosted MySQL database and its public connection details. Never commit `.env` or publish database passwords.

Real-time WebSocket updates are optional and are not included in this starter version.
