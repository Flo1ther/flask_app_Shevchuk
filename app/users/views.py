from flask import render_template, request, redirect, url_for, flash, session, make_response
from loguru import logger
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

logger.add("logs/auth.log", format="{time} {level} {message}", level="INFO")
@users_bp.route("/login", methods=["GET", "POST"])
def login():
    from app.forms import LoginForm
    form = LoginForm()

    if form.validate_on_submit():
        logger.info(f"{form.username.data} ({form.password.data}): {form.remember.data}")

        if form.username.data == VALID_USERNAME and form.password.data == VALID_PASSWORD:

            session["user"] = form.username.data
            flash(
                f"Вітаю, {form.username.data}! Remember = {form.remember.data}",
                "success"
            )
            return redirect(url_for("users.profile"))
        else:
            flash("Невірні дані!", "error")
            return redirect(url_for("users.login"))

    return render_template("users/login.html", form=form)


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


@users_bp.route("/add_cookie", methods=["POST"])
def add_cookie():
    if "user" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    key = request.form.get("key")
    value = request.form.get("value")

    resp = make_response(redirect(url_for('users.profile')))
    resp.set_cookie(key, value)

    flash(f"Cookie '{key}' added!", "success")
    return resp


@users_bp.route("/delete_cookie", methods=["POST"])
def delete_cookie():
    if "user" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    key = request.form.get("key")

    resp = make_response(redirect(url_for('users.profile')))
    resp.set_cookie(key, "", expires=0)

    flash(f"Cookie '{key}' deleted.", "info")
    return resp


@users_bp.route("/delete_all_cookies", methods=["POST"])
def delete_all_cookies():
    if "user" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    resp = make_response(redirect(url_for('users.profile')))

    for key in request.cookies.keys():
        resp.set_cookie(key, "", expires=0)

    flash("All cookies deleted.", "warning")
    return resp


@users_bp.route("/set_theme/<theme>")
def set_theme(theme):
    if "user" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    if theme not in ["light", "dark"]:
        flash("Invalid theme.", "error")
        return redirect(url_for("users.profile"))

    session["theme"] = theme
    flash(f"Theme changed to {theme}.", "info")
    return redirect(url_for("users.profile"))
