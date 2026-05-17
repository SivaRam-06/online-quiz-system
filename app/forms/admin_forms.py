from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, BooleanField, SelectField, FieldList, FormField, Form
from wtforms.validators import DataRequired, Length, NumberRange

class OptionSubForm(Form):
    text = StringField('Option text', validators=[DataRequired(), Length(max=255)])
    is_correct = BooleanField('Correct')

class QuizForm(FlaskForm):
    title = StringField('Quiz title', validators=[DataRequired(), Length(max=140)])
    description = TextAreaField('Description', validators=[DataRequired(), Length(max=1024)])
    category = StringField('Category', validators=[DataRequired(), Length(max=80)])
    duration = IntegerField('Duration (minutes)', validators=[DataRequired(), NumberRange(min=1, max=180)])
    passing_score = IntegerField('Passing score', validators=[DataRequired(), NumberRange(min=0, max=100)])
    total_marks = IntegerField('Total marks', validators=[DataRequired(), NumberRange(min=1, max=500)])
    negative_mark = IntegerField('Negative mark per wrong answer', validators=[DataRequired(), NumberRange(min=0, max=100)])
    is_active = BooleanField('Active', default=True)
    submit = StringField('Save Quiz')

class QuestionForm(FlaskForm):
    text = TextAreaField('Question text', validators=[DataRequired(), Length(max=512)])
    question_type = SelectField('Question type', choices=[('multiple', 'Multiple Choice'), ('truefalse', 'True / False')], validators=[DataRequired()])
    marks = IntegerField('Marks', validators=[DataRequired(), NumberRange(min=1, max=20)])
    options = FieldList(FormField(OptionSubForm), min_entries=4, max_entries=6)
    submit = StringField('Save Question')

class UserForm(FlaskForm):
    role = SelectField('Role', choices=[('Student', 'Student'), ('Admin', 'Admin')], validators=[DataRequired()])
    submit = StringField('Update Role')
