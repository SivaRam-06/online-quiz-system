from datetime import datetime
from flask import render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user
from sqlalchemy import func
from app.routes import student_bp
from app import db
from app.models import Quiz, QuizAttempt, Question, Option, Answer

@student_bp.route('/dashboard')
@login_required
def dashboard():
    active_quizzes = Quiz.query.filter_by(is_active=True).order_by(Quiz.created_at.desc()).limit(6).all()
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id).order_by(QuizAttempt.start_time.desc()).limit(5).all()
    total_attempts = QuizAttempt.query.filter_by(user_id=current_user.id).count()
    average_score = db.session.query(func.avg(QuizAttempt.score)).filter_by(user_id=current_user.id).scalar() or 0
    return render_template('student/dashboard.html', quizzes=active_quizzes, attempts=attempts,
                           total_attempts=total_attempts, average_score=round(average_score, 1))

@student_bp.route('/quizzes')
@login_required
def quizzes():
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    quizzes = Quiz.query.filter(Quiz.is_active.is_(True))
    if search:
        quizzes = quizzes.filter(Quiz.title.ilike(f'%{search}%'))
    if category:
        quizzes = quizzes.filter(Quiz.category.ilike(f'%{category}%'))
    quizzes = quizzes.order_by(Quiz.created_at.desc()).all()
    return render_template('student/quizzes.html', quizzes=quizzes, search=search, category=category)

@student_bp.route('/quiz/<int:quiz_id>')
@login_required
def quiz_detail(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    return render_template('student/quiz_detail.html', quiz=quiz)

@student_bp.route('/quiz/<int:quiz_id>/start')
@login_required
def start_quiz(quiz_id):
    quiz = Quiz.query.get_or_404(quiz_id)
    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=quiz.id,
        start_time=datetime.utcnow(),
        status='In Progress'
    )
    db.session.add(attempt)
    db.session.commit()
    return redirect(url_for('student.take_quiz', attempt_id=attempt.id))

@student_bp.route('/attempt/<int:attempt_id>')
@login_required
def take_quiz(attempt_id):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('student.dashboard'))
    quiz = attempt.quiz
    questions = [
        {
            'id': q.id,
            'text': q.text,
            'marks': q.marks,
            'options': [{'id': o.id, 'text': o.text} for o in q.options]
        }
        for q in quiz.questions
    ]
    return render_template('student/quiz_attempt.html', attempt=attempt, quiz=quiz, questions=questions)

@student_bp.route('/attempt/<int:attempt_id>/save', methods=['POST'])
@login_required
def save_answer(attempt_id):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id:
        return jsonify({'status': 'error'}), 403
    question_id = request.form.get('question_id', type=int)
    option_id = request.form.get('option_id', type=int)
    answer_text = request.form.get('answer_text', '')
    answer = Answer.query.filter_by(attempt_id=attempt.id, question_id=question_id).first()
    if not answer:
        answer = Answer(attempt_id=attempt.id, question_id=question_id)
        db.session.add(answer)
    answer.option_id = option_id
    answer.answer_text = answer_text
    db.session.commit()
    return jsonify({'status': 'success'})

@student_bp.route('/attempt/<int:attempt_id>/submit', methods=['POST'])
@login_required
def submit_quiz(attempt_id):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id or attempt.status == 'Completed':
        flash('Cannot submit this quiz.', 'warning')
        return redirect(url_for('student.dashboard'))
    answers = {answer.question_id: answer for answer in attempt.answers}
    score = 0
    correct = 0
    incorrect = 0
    for question in attempt.quiz.questions:
        selected = answers.get(question.id)
        if selected and selected.option and selected.option.is_correct:
            score += question.marks
            correct += 1
        elif selected:
            score -= attempt.quiz.negative_mark
            incorrect += 1
    attempt.end_time = datetime.utcnow()
    attempt.score = max(score, 0)
    attempt.correct_answers = correct
    attempt.incorrect_answers = incorrect
    attempt.status = 'Completed'
    db.session.commit()
    flash('Quiz submitted successfully. Check your score below.', 'success')
    return redirect(url_for('student.results', attempt_id=attempt.id))

@student_bp.route('/results/<int:attempt_id>')
@login_required
def results(attempt_id):
    attempt = QuizAttempt.query.get_or_404(attempt_id)
    if attempt.user_id != current_user.id:
        flash('Unauthorized access.', 'danger')
        return redirect(url_for('student.dashboard'))
    return render_template('student/results.html', attempt=attempt)

@student_bp.route('/leaderboard')
@login_required
def leaderboard():
    top_scores = db.session.query(QuizAttempt).filter(QuizAttempt.status == 'Completed')
    top_scores = top_scores.order_by(QuizAttempt.score.desc()).limit(10).all()
    return render_template('student/leaderboard.html', top_scores=top_scores)
