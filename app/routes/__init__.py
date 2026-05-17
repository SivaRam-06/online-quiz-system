from flask import Blueprint

main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
student_bp = Blueprint('student', __name__, url_prefix='/student')
admin_bp = Blueprint('admin', __name__, url_prefix='/admin')
