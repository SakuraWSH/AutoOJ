import subprocess
import os
import time
import tempfile
import shutil

class TimeoutError(Exception):
    """自定义超时异常"""
    pass

def run_code(code, input_data, time_limit=2, memory_limit=256):
    """
    执行 Python 代码并返回结果

    Args:
        code: Python 代码字符串
        input_data: 标准输入数据
        time_limit: 时间限制（秒）
        memory_limit: 内存限制（MB）

    Returns:
        (status, output, runtime)
        status: 'Success', 'Runtime Error', 'Time Limit', 'Memory Limit'
        output: 程序输出或错误信息
        runtime: 运行时间（毫秒）
    """
    # 创建临时目录用于执行代码
    temp_dir = tempfile.mkdtemp(prefix='judge_')

    try:
        # 将代码写入临时文件
        solution_file = os.path.join(temp_dir, 'solution.py')
        with open(solution_file, 'w', encoding='utf-8') as f:
            f.write(code)

        # 转换输入数据为字节
        input_bytes = input_data.encode('utf-8') if input_data else b''

        # 设置资源限制函数（在 macOS 上部分限制可能无效）
        def set_limits():
            import resource
            # CPU 时间限制
            try:
                resource.setrlimit(resource.RLIMIT_CPU, (time_limit, time_limit + 1))
            except (ValueError, AttributeError):
                pass
            # 内存限制（在 macOS 上 AS 不起作用，使用 RLIMIT_DATA）
            try:
                memory_bytes = memory_limit * 1024 * 1024
                resource.setrlimit(resource.RLIMIT_DATA, (memory_bytes, memory_bytes))
            except (ValueError, AttributeError):
                pass

        # 记录开始时间
        start_time = time.time()

        # 执行代码
        try:
            result = subprocess.run(
                ['python3', solution_file],
                input=input_bytes,
                capture_output=True,
                timeout=time_limit,
                preexec_fn=set_limits,
                cwd=temp_dir,
                text=False
            )

            runtime = (time.time() - start_time) * 1000  # 转换为毫秒

            # 检查返回码
            if result.returncode != 0:
                error_msg = result.stderr.decode('utf-8', errors='replace')
                return 'Runtime Error', error_msg, runtime

            # 解码输出
            output = result.stdout.decode('utf-8', errors='replace')
            return 'Success', output, runtime

        except subprocess.TimeoutExpired:
            runtime = time_limit * 1000
            return 'Time Limit', f'程序运行超过 {time_limit} 秒时间限制', runtime

        except MemoryError:
            runtime = (time.time() - start_time) * 1000
            return 'Memory Limit', f'程序内存超过 {memory_limit} MB 限制', runtime

        except Exception as e:
            runtime = (time.time() - start_time) * 1000
            return 'Runtime Error', str(e), runtime

    finally:
        # 清理临时目录
        try:
            shutil.rmtree(temp_dir)
        except:
            pass


def compare_output(actual, expected):
    """
    比较实际输出和期望输出

    Args:
        actual: 实际输出
        expected: 期望输出

    Returns:
        bool: 是否匹配
    """
    # 去除首尾空白后比较
    actual_lines = actual.strip().split('\n')
    expected_lines = expected.strip().split('\n')

    # 如果行数不同，直接返回 False
    if len(actual_lines) != len(expected_lines):
        return False

    # 逐行比较
    for actual_line, expected_line in zip(actual_lines, expected_lines):
        if actual_line.strip() != expected_line.strip():
            return False

    return True


def judge_submission(code, test_cases, time_limit=2, memory_limit=256):
    """
    判题：运行多个测试用例

    Args:
        code: Python 代码
        test_cases: 测试用例列表 [TestCase, ...]
        time_limit: 时间限制
        memory_limit: 内存限制

    Returns:
        {
            'status': 'Accepted' | 'Wrong Answer' | 'Runtime Error' | 'Time Limit' | 'Memory Limit',
            'test_cases_passed': int,
            'total_test_cases': int,
            'runtime': float,
            'first_fail_case': dict or None
        }
    """
    total_cases = len(test_cases)
    passed_cases = 0
    total_runtime = 0
    final_status = 'Accepted'
    first_fail_case = None

    for i, test_case in enumerate(test_cases):
        status, output, runtime = run_code(
            code,
            test_case.input_data,
            time_limit,
            memory_limit
        )

        if status == 'Time Limit':
            final_status = 'Time Limit'
            first_fail_case = {
                'index': i + 1,
                'input': test_case.input_data,
                'expected': test_case.expected_output,
                'actual': output,
                'error': output
            }
            break

        if status == 'Runtime Error':
            final_status = 'Runtime Error'
            first_fail_case = {
                'index': i + 1,
                'input': test_case.input_data,
                'error': output
            }
            break

        # 比较输出
        if not compare_output(output, test_case.expected_output):
            final_status = 'Wrong Answer'
            first_fail_case = {
                'index': i + 1,
                'input': test_case.input_data,
                'expected': test_case.expected_output,
                'actual': output
            }
            break

        passed_cases += 1
        total_runtime += runtime

    # 只有所有测试用例都通过时才使用总运行时间
    runtime = total_runtime if passed_cases == total_cases else 0

    return {
        'status': final_status,
        'test_cases_passed': passed_cases,
        'total_test_cases': total_cases,
        'runtime': runtime,
        'first_fail_case': first_fail_case
    }
