from flask import Blueprint, render_template

pages = Blueprint('pages', __name__)


@pages.route('/')
def index():
    return render_template('index.html')


@pages.route('/profile')
def profile():
    return render_template('profile.html')


@pages.route('/works')
def works():
    return render_template('works.html')


@pages.route('/contact')
def contact():
    return render_template('contact.html')
