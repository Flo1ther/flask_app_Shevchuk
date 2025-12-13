from datetime import datetime, timezone

from flask import (
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    make_response
)

from loguru import logger
from flask_login import (
    login_user,
    logout_user,
    login_required,
    current_user
)

from . import users_bp
from app.users.models import User
from app.forms import (
    LoginForm,
    RegistrationForm,
    UpdateAccountForm,
    ChangePasswordForm
)
from app.models import db



@users_bp.before_request
def update_last_seen():
    if current_user.is_authenticated:
        current_user.last_seen = datetime.now(timezone.utc)
        db.session.commit()



@users_bp.route("/hi/<name>")
def greetings(name):
    age = request.args.get("age")
    return render_template("users/hi.html", name=name, age=age)


@users_bp.route("/admin")
def admin_page():
    return render_template(
        "users/hi.html",
        role="ADMINISTRATOR",
        name="ADMINISTRATOR",
        age=45
    )


logger.add(
    "logs/auth.log",
    format="{time} {level} {message}",
    level="INFO"
)


@users_bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()

    if form.validate_on_submit():
        user = User.query.filter(
            (User.username == form.username.data) |
            (User.email == form.username.data)
        ).first()

        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Login successful", "success")
            return redirect(url_for("users.profile"))

        flash("Invalid username/email or password", "error")

    return render_template("users/login.html", form=form)


@users_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out", "info")
    return redirect(url_for("users.login"))



@users_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    form = UpdateAccountForm()

    if request.method == "GET":
        form.username.data = current_user.username
        form.email.data = current_user.email
        form.about_me.data = current_user.about_me

    if form.validate_on_submit():
        current_user.username = form.username.data
        current_user.email = form.email.data
        current_user.about_me = form.about_me.data

        db.session.commit()
        flash("Profile updated successfully", "success")
        return redirect(url_for("users.profile"))

    return render_template(
        "users/profile.html",
        form=form,
        cookies=request.cookies
    )



@users_bp.route("/change_password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()

    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Current password is incorrect", "error")
            return redirect(url_for("users.change_password"))

        current_user.set_password(form.new_password.data)
        db.session.commit()

        flash("Password changed successfully", "success")
        return redirect(url_for("users.profile"))

    return render_template("users/change_password.html", form=form)



@users_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.profile"))

    form = RegistrationForm()

    if form.validate_on_submit():
        user = User(
            username=form.username.data,
            email=form.email.data
        )
        user.set_password(form.password.data)

        db.session.add(user)
        db.session.commit()

        flash("Registration successful", "success")
        return redirect(url_for("users.login"))

    return render_template("users/register.html", form=form)



@users_bp.route("/add_cookie", methods=["POST"])
def add_cookie():
    if "username" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    key = request.form.get("key")
    value = request.form.get("value")

    resp = make_response(redirect(url_for("users.profile")))
    resp.set_cookie(key, value)

    flash(f"Cookie '{key}' added!", "success")
    return resp


@users_bp.route("/delete_cookie", methods=["POST"])
def delete_cookie():
    if "username" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    key = request.form.get("key")

    resp = make_response(redirect(url_for("users.profile")))
    resp.set_cookie(key, "", expires=0)

    flash(f"Cookie '{key}' deleted.", "info")
    return resp


@users_bp.route("/delete_all_cookies", methods=["POST"])
def delete_all_cookies():
    if "username" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    resp = make_response(redirect(url_for("users.profile")))

    for key in request.cookies.keys():
        resp.set_cookie(key, "", expires=0)

    flash("All cookies deleted.", "warning")
    return resp


@users_bp.route("/set_theme/<theme>")
def set_theme(theme):
    if "username" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("users.login"))

    if theme not in ["light", "dark"]:
        flash("Invalid theme.", "error")
        return redirect(url_for("users.profile"))

    session["theme"] = theme
    flash(f"Theme changed to {theme}.", "info")
    return redirect(url_for("users.profile"))


@users_bp.route("/list")
@login_required
def users_list():
    users = User.query.all()
    count = len(users)

    return render_template(
        "users/users_list.html",
        users=users,
        count=count
    )
