# 在线代码评测系统 (Online Judge)

一个在线代码评测系统，用于学生提交 Python 代码、自动编译运行并判断对错。

## 功能特性

- ✅ 用户认证：注册、登录、登出功能
- ✅ 权限管理：普通用户只能查看自己的提交，管理员可查看所有提交
- ✅ 题目管理：创建和管理编程题目
- ✅ 在线代码编辑器：集成 CodeMirror 编辑器
- ✅ 自动判题：自动编译和运行学生代码
- ✅ 多测试用例：支持多个测试用例验证
- ✅ 详细结果：显示通过/失败状态、错误详情
- ✅ 提交记录：查看历史提交记录
- ✅ AI 错误分析：自动分析代码错误并给出修改建议（需配置智谱 API）

## 技术栈

- **后端**: Flask 3.0.0
- **数据库**: SQLite
- **前端**: HTML + CSS + JavaScript + CodeMirror
- **AI 服务**: 智谱 GLM-4.7（代码错误分析）
- **配置管理**: python-dotenv

## 项目结构

```
online-judge/
├── app.py                 # Flask 主程序
├── models.py              # 数据库模型
├── judge.py               # 代码执行引擎
├── zhipu_ai.py            # 智谱 AI 错误分析模块
├── init_problems.py       # 数据库初始化脚本
├── requirements.txt        # 依赖包
├── .env.example          # 环境变量配置示例
├── templates/
│   ├── base.html          # 基础模板
│   ├── index.html         # 首页（题目列表）
│   ├── login.html         # 登录页面
│   ├── register.html      # 注册页面
│   ├── problem.html       # 题目详情
│   ├── result.html        # 提交结果
│   ├── submissions.html   # 提交记录列表
│   ├── view_submission.html  # 查看提交详情
│   └── admin_users.html   # 用户管理（管理员）
├── static/
│   └── css/
│       └── style.css
└── data/
    └── judge.db           # SQLite 数据库（自动生成，不提交到 git）
```

## 安装和运行

### 1. 安装依赖

```bash
pip3 install -r requirements.txt
```

### 2. 配置环境变量

复制环境变量配置文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置以下变量：

```bash
# Flask Secret Key（用于 session 加密，生产环境必须修改）
SECRET_KEY=your-secret-key-here

# 智谱 AI API KEY（用于代码错误分析，可选）
# 获取地址：https://open.bigmodel.cn/
ZHIPU_API_KEY=your_zhipu_api_key_here
```

**注意**：
- `SECRET_KEY` 是必需的，用于 session 安全加密
- `ZHIPU_API_KEY` 是可选的，不配置则无法使用 AI 错误分析功能
- `.env` 文件已配置在 `.gitignore` 中，不会提交到 git

### 3. 初始化数据库

```bash
python3 init_problems.py
```

这会创建数据库表并添加 5 道示例题目：
- Hello World
- 两数之和
- 斐波那契数列
- 冒泡排序
- 计算阶乘

### 4. 启动服务器

```bash
python3 app.py
```

服务器默认运行在 `http://localhost:5001`

如果端口 5001 被占用，可以修改 `app.py` 中的端口号。

### 5. 访问系统

打开浏览器访问：`http://localhost:5001`

## 使用说明

### 用户注册与登录

1. 首次访问需要注册账号
2. 第一个注册的用户会自动设为**管理员**
3. 管理员可以通过用户管理页面设置其他用户的管理员权限

### 学生使用

1. 登录系统后浏览题目列表
2. 点击题目查看题目描述和示例
3. 在代码编辑器中编写解决方案
4. 点击"提交代码"按钮
5. 查看判题结果（通过/失败/错误）
6. 可以查看自己的历史提交记录

### 管理员使用

1. 查看所有用户的提交记录
2. 通过"用户管理"页面管理用户权限（设置/取消管理员）
3. 添加新题目（参考下方方法）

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

## AI 错误分析

当提交未通过时（Wrong Answer / Runtime Error / Time Limit），系统会自动调用智谱 AI 分析代码错误并给出修改建议。

**配置要求**：
- 需要在 `.env` 文件中设置 `ZHIPU_API_KEY`
- 获取 API Key：https://open.bigmodel.cn/

**AI 分析内容**：
- Wrong Answer：分析输出不符的原因，指出代码逻辑问题
- Runtime Error：解释错误类型和原因，提供修复建议
- Time Limit：分析时间复杂度问题，提供优化建议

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
- 添加排行榜功能
- 使用 Docker 容器进行更安全的隔离
- 使用 Redis 队列异步判题（支持高并发）
- 添加题目标签和分类
- 添加代码编辑器的自动补全功能
- 增加更多 AI 辅助功能（代码提示、代码优化建议）

## License

MIT License
