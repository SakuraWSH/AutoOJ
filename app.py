import os
from flask import Flask, render_template, request, redirect, url_for
from models import db, Problem, TestCase, Submission
from judge import judge_submission
from datetime import datetime

# 获取当前脚本所在目录的绝对路径
basedir = os.path.abspath(os.path.dirname(__file__))

app = Flask(__name__)

# Render 环境下数据库路径
if os.environ.get('RENDER'):
    # Render 使用 /tmp 目录存储临时数据
    db_path = '/tmp/judge.db'
else:
    # 本地开发环境
    db_path = os.path.join(basedir, 'data', 'judge.db')

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

db.init_app(app)

# 状态颜色映射
STATUS_COLORS = {
    'Accepted': 'green',
    'Wrong Answer': 'red',
    'Runtime Error': 'orange',
    'Time Limit': 'yellow',
    'Pending': 'gray',
}

@app.route('/')
def index():
    """首页 - 题目列表"""
    problems = Problem.query.order_by(Problem.id).all()
    return render_template('index.html', problems=problems)

@app.route('/problem/<int:problem_id>')
def problem(problem_id):
    """题目详情页面"""
    problem = Problem.query.get_or_404(problem_id)
    sample_cases = TestCase.query.filter_by(problem_id=problem_id, is_sample=True).all()
    return render_template('problem.html', problem=problem, sample_cases=sample_cases)

@app.route('/submit', methods=['POST'])
def submit():
    """提交代码"""
    problem_id = request.form.get('problem_id')
    code = request.form.get('code')

    if not code or not code.strip():
        return redirect(url_for('problem', problem_id=problem_id))

    problem = Problem.query.get_or_404(problem_id)
    test_cases = TestCase.query.filter_by(problem_id=problem_id).all()

    # 创建提交记录
    submission = Submission(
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

    # 存储第一次失败的信息（用于显示错误详情）
    submission.error_info = result.get('first_fail_case')

    db.session.commit()

    return render_template('result.html', submission=submission, problem=problem, error_info=result.get('first_fail_case'))

@app.route('/submissions/<int:problem_id>')
def submissions(problem_id):
    """查看某个题目的所有提交"""
    problem = Problem.query.get_or_404(problem_id)
    all_submissions = Submission.query.filter_by(problem_id=problem_id).order_by(Submission.id.desc()).limit(20).all()
    return render_template('submissions.html', problem=problem, submissions=all_submissions)

@app.route('/submission/<int:submission_id>')
def view_submission(submission_id):
    """查看某次提交的详情"""
    submission = Submission.query.get_or_404(submission_id)
    problem = Problem.query.get_or_404(submission.problem_id)
    return render_template('view_submission.html', submission=submission, problem=problem)

@app.template_filter('status_color')
def status_color(status):
    """返回状态对应的颜色"""
    return STATUS_COLORS.get(status, 'gray')

# 初始化数据库
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    # Render 环境变量中端口号是 PORT
    port = int(os.environ.get('PORT', 5001))
    # Render 环境下关闭 debug 模式
    debug = os.environ.get('RENDER') is None
    app.run(debug=debug, port=port, host='0.0.0.0')
