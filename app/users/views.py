from flask import render_template, request
from . import users_bp

@users_bp.route("/hi/<name>")
def greetings(name):
    age = request.args.get("age")
    return render_template("users/hi.html", name=name, age=age)

@users_bp.route("/admin")
def admin_page():
    return render_template("users/hi.html", role="ADMINISTRATOR", name="ADMINISTRATOR", age=45)