# 在线代码评测系统 (Online Judge)

一个简单的在线代码评测系统，用于学生提交 Python 代码、自动编译运行并判断对错。

## 功能特性

- ✅ 题目管理：创建和管理编程题目
- ✅ 在线代码编辑器：集成 CodeMirror 编辑器
- ✅ 自动判题：自动编译和运行学生代码
- ✅ 多测试用例：支持多个测试用例验证
- ✅ 详细结果：显示通过/失败状态、错误详情
- ✅ 提交记录：查看历史提交记录
- ✅ 无需登录：简单易用，适合班级内部使用

## 技术栈

- **后端**: Flask 3.0.0
- **数据库**: SQLite
- **前端**: HTML + CSS + JavaScript + CodeMirror

## 项目结构

```
online-judge/
├── app.py                 # Flask 主程序
├── models.py              # 数据库模型
├── judge.py               # 代码执行引擎
├── init_problems.py       # 数据库初始化脚本
├── requirements.txt        # 依赖包
├── templates/
│   ├── base.html          # 基础模板
│   ├── index.html         # 首页（题目列表）
│   ├── problem.html       # 题目详情
│   ├── result.html        # 提交结果
│   ├── submissions.html   # 提交记录列表
│   └── view_submission.html  # 查看提交详情
├── static/
│   └── css/
│       └── style.css
└── data/
    └── judge.db           # SQLite 数据库
```

## 安装和运行

### 1. 安装依赖

```bash
pip3 install -r requirements.txt
```

### 2. 初始化数据库

```bash
python3 init_problems.py
```

这会创建数据库表并添加 5 道示例题目：
- Hello World
- 两数之和
- 斐波那契数列
- 冒泡排序
- 计算阶乘

### 3. 启动服务器

```bash
python3 app.py
```

服务器默认运行在 `http://localhost:5001`

如果端口 5001 被占用，可以修改 `app.py` 中的端口号。

### 4. 访问系统

打开浏览器访问：`http://localhost:5001`

## 使用说明

### 学生使用

1. 访问首页，浏览题目列表
2. 点击题目查看题目描述和示例
3. 在代码编辑器中编写解决方案
4. 点击"提交代码"按钮
5. 查看判题结果（通过/失败/错误）
6. 可以查看历史提交记录

### 老师使用（添加新题目）

1. 使用 SQLite 客户端连接 `data/judge.db`
2. 向 `problems` 表插入新题目
3. 向 `test_cases` 表插入对应的测试用例

示例 SQL：

```sql
INSERT INTO problems (title, description, difficulty, time_limit, memory_limit)
VALUES ('新题目', '题目描述', '简单', 2, 256);

-- 假设新题目 ID 为 6
INSERT INTO test_cases (problem_id, input_data, expected_output, is_sample)
VALUES
  (6, '测试输入1', '期望输出1', 1),  -- 示例测试用例
  (6, '测试输入2', '期望输出2', 0);  -- 隐藏测试用例
```

或者编写一个 Python 脚本来添加题目，参考 `init_problems.py`。

## 判题状态说明

| 状态 | 含义 |
|------|------|
| ✅ Accepted | 所有测试用例通过 |
| ❌ Wrong Answer | 输出与期望不符 |
| ⚠️ Runtime Error | 运行时错误（如除零、未定义变量） |
| ⏱️ Time Limit | 超过时间限制 |

## 安全考虑

- 使用临时目录隔离代码执行环境
- 设置 CPU 和内存资源限制
- 超时控制防止无限循环

## 注意事项

1. 这是一个教学工具，主要用于课堂练习
2. 生产环境需要更严格的安全措施
3. 代码执行在本地服务器上，注意防止恶意代码

## 扩展方向

- 支持更多编程语言（C/C++, Java, JavaScript）
- 添加用户账户系统
- 添加排行榜功能
- 使用 Docker 容器进行更安全的隔离
- 使用 Redis 队列异步判题（支持高并发）
- 添加题目标签和分类
- 添加代码编辑器的自动补全功能

## License

MIT License
