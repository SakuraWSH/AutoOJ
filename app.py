import os
import logging
from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
from models import db, Problem, TestCase, Submission, User
from judge import judge_submission
from zhipu_ai import analyze_error
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv

# 获取当前脚本所在目录的绝对路径
basedir = os.path.abspath(os.path.dirname(__file__))

# 加载环境变量（从项目目录的 .env 文件）
env_path = os.path.join(basedir, '.env')
load_dotenv(env_path)

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Render 环境下数据库路径
if os.environ.get('RENDER'):
    db_path = '/tmp/judge.db'
else:
    db_path = os.path.join(basedir, 'data', 'judge.db')

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# 禁用连接池（SQLite 不需要）
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_pre_ping': True,
    'poolclass': None,
}

db.init_app(app)

# 状态颜色映射
STATUS_COLORS = {
    'Accepted': 'green',
    'Wrong Answer': 'red',
    'Runtime Error': 'orange',
    'Time Limit': 'yellow',
    'Pending': 'gray',
}

# UTC+8 时区 (北京时间)
BEIJING_TZ = timezone(timedelta(hours=8))


def format_beijing_time(dt):
    """将 UTC 时间转换为 UTC+8 (北京时间) 格式化显示"""
    if dt is None:
        return '-'
    if dt.tzinfo is None:
        # 假设数据库中存储的是 UTC 时间
        dt = dt.replace(tzinfo=timezone.utc)
    # 转换为 UTC+8
    beijing_time = dt.astimezone(BEIJING_TZ)
    return beijing_time.strftime('%Y-%m-%d %H:%M:%S (UTC+8)')


def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """管理员权限验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录', 'warning')
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if not user or not user.is_admin:
            flash('需要管理员权限', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """首页 - 题目列表"""
    problems = Problem.query.order_by(Problem.id).all()
    return render_template('index.html', problems=problems)


@app.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and user.check_password(password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash(f'欢迎回来，{user.username}！', 'success')
            return redirect(url_for('index'))
        else:
            flash('用户名或密码错误', 'danger')

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')

        # 验证输入
        if not username or not password:
            flash('请填写所有字段', 'warning')
        elif len(username) < 3:
            flash('用户名至少3个字符', 'warning')
        elif len(password) < 6:
            flash('密码至少6个字符', 'warning')
        elif password != confirm_password:
            flash('两次密码不一致', 'warning')
        elif User.query.filter_by(username=username).first():
            flash('用户名已存在', 'danger')
        else:
            # 创建新用户
            user = User(username=username)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            # 如果是第一个用户，设为管理员
            if User.query.count() == 1:
                user.is_admin = True
                db.session.commit()
                flash('第一个用户自动设为管理员！', 'info')

            flash('注册成功，请登录', 'success')
            return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/logout')
def logout():
    """用户登出"""
    session.clear()
    flash('已退出登录', 'info')
    return redirect(url_for('index'))


@app.route('/problem/<int:problem_id>')
@login_required
def problem(problem_id):
    """题目详情页面"""
    problem = Problem.query.get_or_404(problem_id)
    sample_cases = TestCase.query.filter_by(problem_id=problem_id, is_sample=True).all()
    return render_template('problem.html', problem=problem, sample_cases=sample_cases)


@app.route('/submit', methods=['POST'])
@login_required
def submit():
    """提交代码"""
    problem_id = request.form.get('problem_id')
    code = request.form.get('code')

    if not code or not code.strip():
        return redirect(url_for('problem', problem_id=problem_id))

    problem = Problem.query.get_or_404(problem_id)
    test_cases = TestCase.query.filter_by(problem_id=problem_id).all()
    user_id = session.get('user_id')

    # 创建提交记录
    submission = Submission(
        user_id=user_id,
        problem_id=problem_id,
        code=code,
        status='Pending',
        total_test_cases=len(test_cases),
        created_at=datetime.utcnow()
    )
    db.session.add(submission)
    db.session.commit()

    # 执行判题
    result = judge_submission(
        code,
        test_cases,
        problem.time_limit,
        problem.memory_limit
    )

    # 更新提交记录
    submission.status = result['status']
    submission.test_cases_passed = result['test_cases_passed']
    submission.runtime = result['runtime']
    submission.error_info = result.get('first_fail_case')

    db.session.commit()

    # 如果提交失败，调用 AI 分析错误原因（同步执行）
    ai_suggestion = None
    if submission.status != 'Accepted':
        try:
            logger.info(f"开始 AI 分析提交 {submission.id}")
            error_info_for_ai = {
                'status': submission.status,
                'input': submission.error_info.get('input', '') if submission.error_info else '',
                'expected': submission.error_info.get('expected', '') if submission.error_info else '',
                'actual': submission.error_info.get('actual', '') if submission.error_info else '',
                'error': submission.error_info.get('error', '') if submission.error_info else '',
            }
            ai_suggestion = analyze_error(
                problem.title,
                problem.description,
                code,
                error_info_for_ai
            )

            # 更新 AI 分析结果
            submission.ai_suggestion = ai_suggestion
            db.session.commit()
            logger.info(f"提交 {submission.id} 的 AI 分析已保存")

        except Exception as e:
            logger.error(f"提交 {submission.id} 的 AI 分析出错: {e}", exc_info=True)
            ai_suggestion = f"AI 分析失败: {str(e)}"
            submission.ai_suggestion = ai_suggestion
            db.session.commit()

    return render_template('result.html', submission=submission, problem=problem, error_info=result.get('first_fail_case'))


@app.route('/submissions/<int:problem_id>')
@login_required
def submissions(problem_id):
    """查看某个题目的所有提交"""
    problem = Problem.query.get_or_404(problem_id)
    user_id = session.get('user_id')
    is_admin = session.get('is_admin', False)

    if is_admin:
        # 管理员可以看到所有提交
        all_submissions = Submission.query.filter_by(problem_id=problem_id).order_by(Submission.id.desc()).limit(50).all()
    else:
        # 普通用户只能看到自己的提交
        all_submissions = Submission.query.filter_by(problem_id=problem_id, user_id=user_id).order_by(Submission.id.desc()).limit(50).all()

    return render_template('submissions.html', problem=problem, submissions=all_submissions)


@app.route('/submission/<int:submission_id>')
@login_required
def view_submission(submission_id):
    """查看某次提交的详情"""
    submission = Submission.query.get_or_404(submission_id)
    problem = Problem.query.get_or_404(submission.problem_id)
    user_id = session.get('user_id')
    is_admin = session.get('is_admin', False)

    # 权限检查：只能查看自己的提交，或管理员可以查看所有
    if not is_admin and submission.user_id != user_id:
        flash('无权查看此提交记录', 'danger')
        return redirect(url_for('submissions', problem_id=problem.id))

    return render_template('view_submission.html', submission=submission, problem=problem)


@app.route('/admin/users')
@admin_required
def admin_users():
    """管理员 - 用户管理"""
    users = User.query.order_by(User.id).all()
    return render_template('admin_users.html', users=users)


@app.route('/admin/toggle_admin/<int:user_id>')
@admin_required
def toggle_admin(user_id):
    """管理员 - 切换用户管理员状态"""
    user = User.query.get_or_404(user_id)
    user.is_admin = not user.is_admin
    db.session.commit()
    flash(f'{user.username} 的管理员状态已更新', 'success')
    return redirect(url_for('admin_users'))


@app.template_filter('status_color')
def status_color(status):
    """返回状态对应的颜色"""
    return STATUS_COLORS.get(status, 'gray')


@app.template_filter('beijing_time')
def beijing_time_filter(dt):
    """将时间转换为 UTC+8 (北京时间) 格式化显示"""
    return format_beijing_time(dt)


@app.template_filter('nl2br')
def nl2br_filter(text):
    """将换行符转换为 HTML <br> 标签"""
    if text is None:
        return ''
    return text.replace('\n', '<br>')


# 初始化数据库
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5001))
    debug = os.environ.get('RENDER') is None
    # 禁用多线程以避免 SQLite 并发写入问题
    app.run(debug=debug, port=port, host='0.0.0.0', threaded=False)
