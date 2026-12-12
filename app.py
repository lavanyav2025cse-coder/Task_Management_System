import os
from functools import wraps

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "task_manager"),
        port=int(os.getenv("DB_PORT", "3306"))
    )

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped

@app.route("/")
def home():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email, and a password of at least 8 characters.", "error")
            return render_template("register.html")

        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
                (name, email, generate_password_hash(password))
            )
            conn.commit()
            flash("Account created. Please log in.", "success")
            return redirect(url_for("login"))
        except mysql.connector.IntegrityError:
            flash("An account with that email already exists.", "error")
        finally:
            cursor.close()
            conn.close()

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, password_hash FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            return redirect(url_for("dashboard"))

        flash("Incorrect email or password.", "error")
    return render_template("login.html")

@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    status = request.args.get("status", "All")
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    if status in ("Pending", "In Progress", "Completed"):
        cursor.execute(
            "SELECT * FROM tasks WHERE user_id = %s AND status = %s ORDER BY created_at DESC",
            (session["user_id"], status)
        )
    else:
        cursor.execute(
            "SELECT * FROM tasks WHERE user_id = %s ORDER BY created_at DESC",
            (session["user_id"],)
        )
    tasks = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template("dashboard.html", tasks=tasks, current_status=status)

@app.route("/tasks/create", methods=["POST"])
@login_required
def create_task():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    due_date = request.form.get("due_date") or None

    if not title:
        flash("Task title is required.", "error")
    else:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO tasks (user_id, title, description, due_date) VALUES (%s, %s, %s, %s)",
            (session["user_id"], title, description, due_date)
        )
        conn.commit()
        cursor.close()
        conn.close()
        flash("Task added successfully.", "success")
    return redirect(url_for("dashboard"))

@app.route("/tasks/<int:task_id>/update", methods=["POST"])
@login_required
def update_task(task_id):
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    status = request.form.get("status", "Pending")
    due_date = request.form.get("due_date") or None

    if not title or status not in ("Pending", "In Progress", "Completed"):
        flash("Enter a title and select a valid status.", "error")
        return redirect(url_for("dashboard"))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE tasks SET title = %s, description = %s, status = %s, due_date = %s
           WHERE id = %s AND user_id = %s""",
        (title, description, status, due_date, task_id, session["user_id"])
    )
    conn.commit()
    changed = cursor.rowcount
    cursor.close()
    conn.close()
    flash("Task updated." if changed else "Task not found.", "success" if changed else "error")
    return redirect(url_for("dashboard"))

@app.route("/tasks/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s AND user_id = %s", (task_id, session["user_id"]))
    conn.commit()
    deleted = cursor.rowcount
    cursor.close()
    conn.close()
    flash("Task deleted." if deleted else "Task not found.", "success" if deleted else "error")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(debug=True)
