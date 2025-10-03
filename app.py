from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from forms import RegistrationForm, LoginForm, TaskForm

app = Flask(__name__)
app.secret_key = "supersecretkey"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False



from models import db,User, Task

db.init_app(app)


# Home → redirect to login
@app.route("/")
def home():
    return redirect(url_for("login"))

# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        existing_user = User.query.filter_by(username=form.username.data).first()
        if existing_user:
            flash("Username already exists", "danger")
        else:
            user = User(username=form.username.data, password=form.password.data)
            db.session.add(user)
            db.session.commit()
            flash("Registration successful! Login now.", "success")
            return redirect(url_for("login"))
    return render_template("register.html", form=form)

# Login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session["user_id"] = user.id
            session["username"] = user.username
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))  # ✅ redirect after POST
        else:
            flash("Invalid credentials", "danger")
            return redirect(url_for("login"))  # ✅ redirect after POST
    return render_template("login.html")


# Dashboard
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    if "user_id" not in session:
        flash("Please login first", "warning")
        return redirect(url_for("login"))

    form = TaskForm()
    if form.validate_on_submit():
        task = Task(title=form.title.data, user_id=session["user_id"])
        db.session.add(task)
        db.session.commit()
        flash("Task added successfully!", "success")
        return redirect(url_for("dashboard"))  # POST → Redirect → GET

    tasks = Task.query.filter_by(user_id=session["user_id"]).all()
    return render_template("dashboard.html", form=form, tasks=tasks, username=session["username"])

# Complete task
@app.route("/complete/<int:task_id>")
def complete(task_id):
    task = Task.query.get_or_404(task_id)
    task.done = True
    db.session.commit()
    flash("Task marked as completed!", "info")
    return redirect(url_for("dashboard"))

# Delete task
@app.route("/delete/<int:task_id>")
def delete(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted!", "info")
    return redirect(url_for("dashboard"))

# Logout
@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully", "info")
    return redirect(url_for("login"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
