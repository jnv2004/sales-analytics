from flask import Blueprint, render_template, redirect, url_for

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    return redirect(url_for('main.login_page'))


@main_bp.route('/login')
def login_page():
    return render_template('login.html')


@main_bp.route('/register')
def register_page():
    return render_template('register.html')


@main_bp.route('/dashboard')
def dashboard_page():
    return render_template('dashboard.html')


@main_bp.route('/upload')
def upload_page():
    return render_template('upload.html')


@main_bp.route('/analytics')
def analytics_page():
    return render_template('analytics.html')


@main_bp.route('/admin')
def admin_page():
    return render_template('admin.html')
