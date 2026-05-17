from app import db
from app.models import Role, User, Quiz, Question, Option


def seed_data():
    if Role.query.count() == 0:
        admin_role = Role(name='Admin')
        student_role = Role(name='Student')
        db.session.add_all([admin_role, student_role])
        db.session.commit()
    else:
        admin_role = Role.query.filter_by(name='Admin').first()
        student_role = Role.query.filter_by(name='Student').first()

    if User.query.filter_by(email='admin@quizapp.com').first() is None:
        admin_user = User(username='admin', email='admin@quizapp.com', role=admin_role)
        admin_user.set_password('Admin123!')
        db.session.add(admin_user)

    if Quiz.query.count() == 0:
        sample_quiz = Quiz(
            title='General Knowledge Challenge',
            description='A short assessment with randomized questions across trending categories.',
            category='General',
            duration=15,
            passing_score=60,
            total_marks=20,
            negative_mark=1.0,
            is_active=True
        )
        db.session.add(sample_quiz)
        db.session.flush()

        q1 = Question(quiz_id=sample_quiz.id, text='Which planet is known as the Red Planet?', question_type='multiple', marks=2)
        q2 = Question(quiz_id=sample_quiz.id, text='HTML is used to structure content on the web.', question_type='truefalse', marks=2)
        q3 = Question(quiz_id=sample_quiz.id, text='What does CPU stand for?', question_type='multiple', marks=2)
        db.session.add_all([q1, q2, q3])
        db.session.flush()

        options = [
            Option(question_id=q1.id, text='Mars', is_correct=True),
            Option(question_id=q1.id, text='Venus', is_correct=False),
            Option(question_id=q1.id, text='Jupiter', is_correct=False),
            Option(question_id=q1.id, text='Saturn', is_correct=False),
            Option(question_id=q2.id, text='True', is_correct=True),
            Option(question_id=q2.id, text='False', is_correct=False),
            Option(question_id=q3.id, text='Central Processing Unit', is_correct=True),
            Option(question_id=q3.id, text='Computer Programming Unit', is_correct=False),
            Option(question_id=q3.id, text='Central Power Unit', is_correct=False),
            Option(question_id=q3.id, text='Control Processing Utility', is_correct=False),
        ]
        db.session.add_all(options)

    db.session.commit()
