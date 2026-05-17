from flask import render_template, request, current_app
from app.routes import main_bp
from app.models import Quiz

@main_bp.route('/')
def index():
    featured = Quiz.query.filter_by(is_active=True).order_by(Quiz.created_at.desc()).limit(6).all()
    categories = ['General', 'Science', 'Math', 'Technology']
    return render_template('index.html', featured=featured, categories=categories)

@main_bp.route('/about')
def about():
    return render_template('about.html')

@main_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        current_app.logger.info('Contact form submitted: %s', request.form)
    return render_template('contact.html')

@main_bp.app_errorhandler(404)
def not_found_error(error):
    return render_template('errors/404.html'), 404

@main_bp.app_errorhandler(500)
def internal_error(error):
    return render_template('errors/500.html'), 500
