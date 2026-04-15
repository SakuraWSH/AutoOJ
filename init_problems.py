from app import app
from models import db, Problem, TestCase

def init_db():
    """初始化数据库，添加示例题目"""
    with app.app_context():
        # 创建所有表
        db.create_all()
        print("数据库表已创建。")

        # 检查是否已有数据
        if Problem.query.count() > 0:
            print("数据库中已有题目，跳过初始化。")
            return

        # 题目1: Hello World
        problem1 = Problem(
            title="Hello World",
            description="""编写一个程序，输出 "Hello World"。

注意：
- 输出必须完全匹配，包括大小写和空格
- 不要输出额外的内容""",
            difficulty="简单",
            time_limit=1,
            memory_limit=128
        )
        test_cases1 = [
            TestCase(input_data="", expected_output="Hello World", is_sample=True),
        ]

        # 题目2: 两数之和
        problem2 = Problem(
            title="两数之和",
            description="""给定一个整数数组 nums 和一个目标值 target，请你在数组中找出和为目标值的两个整数，并输出它们的下标（从0开始）。

假设每种输入只会对应一个答案。

注意：
- 第一行输入：数组元素，用空格分隔
- 第二行输入：目标值 target
- 输出：两个下标，用空格分隔""",
            difficulty="简单",
            time_limit=2,
            memory_limit=256
        )
        test_cases2 = [
            TestCase(input_data="2 7 11 15\n9", expected_output="0 1", is_sample=True),
            TestCase(input_data="3 2 4\n6", expected_output="1 2", is_sample=False),
            TestCase(input_data="3 3\n6", expected_output="0 1", is_sample=False),
        ]

        # 题目3: 斐波那契数列
        problem3 = Problem(
            title="斐波那契数列",
            description="""计算斐波那契数列的第 n 项。

斐波那契数列定义：
- F(0) = 0
- F(1) = 1
- F(n) = F(n-1) + F(n-2) (n >= 2)

输入格式：
- 一个整数 n

输出格式：
- 输出 F(n) 的值

示例：
输入: 5
输出: 5
（因为 F(5) = F(4) + F(3) = 3 + 2 = 5）""",
            difficulty="简单",
            time_limit=2,
            memory_limit=256
        )
        test_cases3 = [
            TestCase(input_data="0", expected_output="0", is_sample=True),
            TestCase(input_data="1", expected_output="1", is_sample=True),
            TestCase(input_data="5", expected_output="5", is_sample=False),
            TestCase(input_data="10", expected_output="55", is_sample=False),
        ]

        # 题目4: 冒泡排序
        problem4 = Problem(
            title="冒泡排序",
            description="""给定一个整数数组，使用冒泡排序算法将其升序排序。

输入格式：
- 一行整数，用空格分隔

输出格式：
- 排序后的数组，用空格分隔""",
            difficulty="简单",
            time_limit=2,
            memory_limit=256
        )
        test_cases4 = [
            TestCase(input_data="5 3 8 1 2", expected_output="1 2 3 5 8", is_sample=True),
            TestCase(input_data="1", expected_output="1", is_sample=False),
            TestCase(input_data="3 2 1", expected_output="1 2 3", is_sample=False),
        ]

        # 题目5: 计算阶乘
        problem5 = Problem(
            title="计算阶乘",
            description="""计算给定整数的阶乘。

阶乘定义：
- n! = n × (n-1) × ... × 2 × 1
- 0! = 1

输入格式：
- 一个整数 n

输出格式：
- n! 的值""",
            difficulty="简单",
            time_limit=2,
            memory_limit=256
        )
        test_cases5 = [
            TestCase(input_data="0", expected_output="1", is_sample=True),
            TestCase(input_data="5", expected_output="120", is_sample=True),
            TestCase(input_data="3", expected_output="6", is_sample=False),
            TestCase(input_data="10", expected_output="3628800", is_sample=False),
        ]

        # 添加所有题目
        problems = [
            (problem1, test_cases1),
            (problem2, test_cases2),
            (problem3, test_cases3),
            (problem4, test_cases4),
            (problem5, test_cases5),
        ]

        for problem, test_cases in problems:
            db.session.add(problem)
            for tc in test_cases:
                tc.problem = problem
                db.session.add(tc)

        db.session.commit()
        print(f"成功添加 {len(problems)} 道题目和相应的测试用例！")

if __name__ == '__main__':
    init_db()
