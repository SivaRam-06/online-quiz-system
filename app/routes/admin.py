from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.routes import admin_bp
from app import db
from app.models import Quiz, Question, Option, User, Role
from app.forms.admin_forms import QuizForm, QuestionForm, UserForm

def admin_required(view):
    @login_required
    def wrapped(*args, **kwargs):
        if not current_user.is_admin():
            flash('Admin access required.', 'danger')
            return redirect(url_for('main.index'))
        return view(*args, **kwargs)
    wrapped.__name__ = view.__name__
    return wrapped

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    quiz_count = Quiz.query.count()
    user_count = User.query.count()
    active_quizzes = Quiz.query.filter_by(is_active=True).count()
    return render_template('admin/dashboard.html', quiz_count=quiz_count, user_count=user_count,
                           active_quizzes=active_quizzes)

@admin_bp.route('/quizzes')
@admin_required
def quizzes():
    quizzes = Quiz.query.order_by(Quiz.created_at.desc()).all()
    return render_template('admin/quizzes.html', quizzes=quizzes)

@admin_bp.route('/quizzes/new', methods=['GET', 'POST'])
@admin_required
def create_quiz():
    form = QuizForm()
    if form.validate_on_submit():
        quiz = Quiz(title=form.title.data, description=form.description.data,
                    category=form.category.data, duration=form.duration.data,
                    passing_score=form.passing_score.data,
                    negative_mark=form.negative_mark.data,
                    total_marks=form.total_marks.data,
                    is_active=form.is_active.data)
        db.session.add(quiz)
        db.session.commit()
        flash('Quiz created successfully.', 'success')
        return redirect(url_for('admin.quizzes'))
    return render_template('admin/quiz_form.html', form=form, title='Create Quiz')

@admin_bp.route('/quizzes/<int:quiz_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    form = QuizForm(obj=quiz)
    if form.validate_on_submit():
        quiz.title = form.title.data
        quiz.description = form.description.data
        quiz.category = form.category.data
        quiz.duration = form.duration.data
        quiz.passing_score = form.passing_score.data
        quiz.negative_mark = form.negative_mark.data
        quiz.total_marks = form.total_marks.data
        quiz.is_active = form.is_active.data
        db.session.commit()
        flash('Quiz updated successfully.', 'success')
        return redirect(url_for('admin.quizzes'))
    return render_template('admin/quiz_form.html', form=form, title='Edit Quiz')

@admin_bp.route('/quizzes/<int:quiz_id>/delete', methods=['POST'])
@admin_required
def delete_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    db.session.delete(quiz)
    db.session.commit()
    flash('Quiz deleted successfully.', 'success')
    return redirect(url_for('admin.quizzes'))

@admin_bp.route('/quizzes/<int:quiz_id>/questions')
@admin_required
def quiz_questions(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    return render_template('admin/questions.html', quiz=quiz)

@admin_bp.route('/quizzes/<int:quiz_id>/questions/new', methods=['GET', 'POST'])
@admin_required
def create_question(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    form = QuestionForm()
    if form.validate_on_submit():
        question = Question(quiz_id=quiz.id, text=form.text.data,
                            question_type=form.question_type.data,
                            marks=form.marks.data)
        db.session.add(question)
        db.session.commit()
        for option_data in form.options.data:
            option = Option(question_id=question.id, text=option_data['text'], is_correct=option_data['is_correct'])
            db.session.add(option)
        db.session.commit()
        flash('Question created successfully.', 'success')
        return redirect(url_for('admin.quiz_questions', quiz_id=quiz.id))
    return render_template('admin/question_form.html', form=form, quiz=quiz, title='Create Question')

@admin_bp.route('/questions/<int:question_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_question(question_id):
    question = Question.query.get_or_404(question_id)
    quiz = question.quiz
    form = QuestionForm(obj=question)
    if request.method == 'GET':
        form.options.data = [{'text': option.text, 'is_correct': option.is_correct} for option in question.options]
    if form.validate_on_submit():
        question.text = form.text.data
        question.question_type = form.question_type.data
        question.marks = form.marks.data
        db.session.commit()
        Option.query.filter_by(question_id=question.id).delete()
        for option_data in form.options.data:
            option = Option(question_id=question.id, text=option_data['text'], is_correct=option_data['is_correct'])
            db.session.add(option)
        db.session.commit()
        flash('Question updated successfully.', 'success')
        return redirect(url_for('admin.quiz_questions', quiz_id=quiz.id))
    return render_template('admin/question_form.html', form=form, quiz=quiz, title='Edit Question')

@admin_bp.route('/questions/<int:question_id>/delete', methods=['POST'])
@admin_required
def delete_question(question_id):
    question = Question.query.get_or_404(question_id)
    quiz_id = question.quiz_id
    db.session.delete(question)
    db.session.commit()
    flash('Question deleted successfully.', 'success')
    return redirect(url_for('admin.quiz_questions', quiz_id=quiz_id))

@admin_bp.route('/users')
@admin_required
def users():
    users = User.query.order_by(User.created_at.desc()).all()
    return render_template('admin/users.html', users=users)

@admin_bp.route('/users/<int:user_id>/role', methods=['POST'])
@admin_required
def update_role(user_id):
    user = User.query.get_or_404(user_id)
    role = Role.query.filter_by(name=request.form.get('role')).first()
    if role:
        user.role = role
        db.session.commit()
        flash('User role updated.', 'success')
    return redirect(url_for('admin.users'))

@admin_bp.route('/reports')
@admin_required
def reports():
    quizzes = Quiz.query.order_by(Quiz.created_at.desc()).all()
    return render_template('admin/reports.html', quizzes=quizzes)
