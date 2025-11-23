from flask import render_template, request, redirect, url_for, flash, session
from . import users_bp

VALID_USERNAME = "admin"
VALID_PASSWORD = "12345"

@users_bp.route("/hi/<name>")
def greetings(name):
    age = request.args.get("age")
    return render_template("users/hi.html", name=name, age=age)

@users_bp.route("/admin")
def admin_page():
    return render_template("users/hi.html", role="ADMINISTRATOR", name="ADMINISTRATOR", age=45)

@users_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username == VALID_USERNAME and password == VALID_PASSWORD:
            session["user"] = username
            flash("Successfully logged in!", "success")
            return redirect(url_for("users.profile"))
        else:
            flash("Wrong username or password!", "error")
            return redirect(url_for("users.login"))

    return render_template("users/login.html")

@users_bp.route("/profile")
def profile():
    if "user" not in session:
        flash("You must log in first!", "error")
        return redirect(url_for("users.login"))

    return render_template("users/profile.html",
                           user=session["user"],
                           cookies=request.cookies)

@users_bp.route("/logout")
def logout():
    session.pop("user", None)
    flash("Logged out!", "info")
    return redirect(url_for("users.login"))
