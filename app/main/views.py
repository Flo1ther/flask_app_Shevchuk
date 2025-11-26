from flask import request, redirect, url_for, render_template, abort, flash, session
from loguru import logger
from app.forms import ContactForm
from . import main_bp

@main_bp.route('/')
def main():
    return render_template('base.html')

@main_bp.route('/homepage')
def home():
    """ View for the home page """
    agent = request.user_agent

    return render_template('home.html', agent=agent)

@main_bp.route('/resume')
def about():
    agent = request.user_agent

    return render_template('resume.html', agent=agent)

logger.add("logs/contact.log", format="{time} {level} {message}", level="INFO")
@main_bp.route('/contacts', methods=["GET", "POST"])
def contacts():
    form = ContactForm()

    if form.validate_on_submit():
        logger.info(f"{form.name.data} ({form.email.data}): {form.message.data}")

        flash(
            f"Повідомлення від {form.name.data} ({form.email.data}) успішно надіслано!",
            "success",
        )

        return redirect(url_for("main.contacts"))

    return render_template(
        "contacts.html",
        form=form,
    )