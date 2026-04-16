import requests
import json
import logging
import os

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def get_api_key():
    """获取智谱 API KEY，从环境变量读取"""
    return os.environ.get('ZHIPU_API_KEY', '')


def analyze_error(problem_title, problem_description, user_code, error_info):
    """
    调用智谱 GLM-4.7 分析代码错误

    Args:
        problem_title: 题目标题
        problem_description: 题目描述
        user_code: 用户提交的代码
        error_info: 错误信息（包含状态、测试用例、期望输出、实际输出等）

    Returns:
        str: AI 分析结果
    """
    api_key = get_api_key()
    if not api_key:
        logger.warning("未设置 ZHIPU_API_KEY 环境变量，AI 分析功能将不可用")
        return "AI 分析服务暂不可用：未配置 API KEY。请联系管理员设置 ZHIPU_API_KEY 环境变量。"

    url = "https://open.bigmodel.cn/api/paas/v4/chat/completions"

    # 构建提示词
    prompt = build_analysis_prompt(problem_title, problem_description, user_code, error_info)

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "glm-4-flash",
        "messages": [
            {
                "role": "system",
                "content": "你是一个代码评测助教，擅长帮助学生分析代码错误并给出修改建议。你的回答要简洁明了，重点突出问题所在和解决方法。"
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        "temperature": 0.7,
        "max_tokens": 800
    }

    try:
        logger.info(f"开始调用智谱 API 分析错误: {error_info.get('status', 'Unknown')}")
        response = requests.post(url, headers=headers, data=json.dumps(payload), timeout=30)
        response.raise_for_status()

        result = response.json()
        ai_suggestion = result['choices'][0]['message']['content'].strip()

        logger.info("AI 分析成功完成")
        return ai_suggestion

    except requests.exceptions.Timeout:
        logger.error("智谱 API 请求超时")
        return "AI 分析服务暂时不可用（请求超时），请稍后再试。"
    except requests.exceptions.RequestException as e:
        logger.error(f"智谱 API 请求失败: {e}")
        return f"AI 分析服务暂时不可用: {str(e)}"
    except (KeyError, IndexError) as e:
        logger.error(f"AI 分析结果解析失败: {e}")
        return f"AI 分析结果解析失败: {str(e)}"
    except Exception as e:
        logger.error(f"AI 分析未知错误: {e}")
        return f"AI 分析服务暂时不可用（未知错误）。"


def build_analysis_prompt(problem_title, problem_description, user_code, error_info):
    """
    构建分析提示词
    """
    status = error_info.get('status', 'Unknown')
    input_data = error_info.get('input', '')
    expected_output = error_info.get('expected', '')
    actual_output = error_info.get('actual', '')
    error_message = error_info.get('error', '')

    prompt = f"""请分析以下代码提交的问题：

## 题目信息
**题目**: {problem_title}

**题目描述**:
{problem_description}

## 用户提交的代码
```python
{user_code}
```

## 提交状态
{status}

"""

    if status == 'Wrong Answer':
        prompt += f"""## 错误详情
**测试输入**:
{input_data}

**期望输出**:
{expected_output}

**实际输出**:
{actual_output}

请分析：
1. 为什么用户的输出与期望不符？
2. 代码中存在什么问题？
3. 如何修改代码才能通过测试？

"""
    elif status == 'Runtime Error':
        prompt += f"""## 错误详情
**错误信息**:
{error_message}

请分析：
1. 这是什么类型的运行时错误？
2. 错误的原因是什么？
3. 如何修改代码来解决这个问题？
"""
    elif status == 'Time Limit':
        prompt += """## 错误详情
程序运行时间超过限制。

请分析：
1. 代码的时间复杂度是否过高？
2. 是否存在死循环或低效的算法？
3. 如何优化代码来提高效率？
"""
    else:
        prompt += "请分析代码中可能存在的问题并给出改进建议。"

    return prompt
