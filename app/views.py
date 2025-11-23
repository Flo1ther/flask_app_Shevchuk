from flask import request, redirect, url_for, render_template, abort
from . import app

@app.route('/')
def main():
    return render_template('base.html')

@app.route('/homepage')
def home():
    """ View for the home page """
    agent = request.user_agent

    return render_template('home.html', agent=agent)

@app.route('/resume')
def about():
    agent = request.user_agent

    return render_template('resume.html', agent=agent)

@app.route('/contacts')
def contacts():
    agent = request.user_agent

    return render_template('contacts.html', agent=agent)