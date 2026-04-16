from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """用户表"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    submissions = db.relationship('Submission', backref='user', lazy=True)

    def set_password(self, password):
        """设置密码（加密存储）"""
        # 使用 pbkdf2:sha256 算法，兼容性更好
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')

    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

class Problem(db.Model):
    """题目表"""
    __tablename__ = 'problems'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    difficulty = db.Column(db.String(20))
    time_limit = db.Column(db.Integer, default=2)  # 秒
    memory_limit = db.Column(db.Integer, default=256)  # MB
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    test_cases = db.relationship('TestCase', backref='problem', lazy=True, cascade='all, delete-orphan')
    submissions = db.relationship('Submission', backref='problem', lazy=True)

    def __repr__(self):
        return f'<Problem {self.id}: {self.title}>'

class TestCase(db.Model):
    """测试用例表"""
    __tablename__ = 'test_cases'

    id = db.Column(db.Integer, primary_key=True)
    problem_id = db.Column(db.Integer, db.ForeignKey('problems.id'), nullable=False)
    input_data = db.Column(db.Text, nullable=False)
    expected_output = db.Column(db.Text, nullable=False)
    is_sample = db.Column(db.Boolean, default=False)  # 是否为示例测试用例（显示给学生）

    def __repr__(self):
        return f'<TestCase {self.id} for Problem {self.problem_id}>'

class Submission(db.Model):
    """提交记录表"""
    __tablename__ = 'submissions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    problem_id = db.Column(db.Integer, db.ForeignKey('problems.id'), nullable=False)
    code = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='Pending')  # Pending, Accepted, Wrong Answer, Time Limit, Runtime Error
    test_cases_passed = db.Column(db.Integer, default=0)
    total_test_cases = db.Column(db.Integer, default=0)
    runtime = db.Column(db.Float)  # 毫秒
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    error_info = db.Column(db.JSON)  # 存储错误详情（JSON格式）
    ai_suggestion = db.Column(db.Text)  # AI 分析建议

    def __repr__(self):
        return f'<Submission {self.id}: {self.status}>'
