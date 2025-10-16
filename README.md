# AI 生辰八字算命系统

基于 OpenAI 和 FastAPI 的生辰八字算命应用系统，结合传统命理学与现代 AI 技术。

## 功能特性

- 🔐 **用户认证系统** - 用户注册、登录、JWT 身份验证
- 🎯 **生辰八字计算** - 精确计算年柱、月柱、日柱、时柱
- 🤖 **AI 智能分析** - 基于 OpenAI GPT 的命理分析
- 📚 **历史记录管理** - 保存和查看算命历史
- 🎨 **响应式界面** - 中国传统风格 UI 设计
- 📱 **移动端适配** - 支持手机、平板等设备

## 技术栈

### 后端
- **FastAPI** - 高性能 Web 框架
- **SQLAlchemy** - ORM 数据库操作
- **Pydantic** - 数据验证和序列化
- **OpenAI API** - AI 智能分析
- **JWT** - 身份认证
- **Alembic** - 数据库迁移

### 前端
- **HTML5 + CSS3 + JavaScript** - 原生前端技术
- **响应式设计** - 适配各种设备
- **中国传统风格** - 古典美学设计

## 快速开始

### 1. 环境要求

- Python 3.8+
- OpenAI API Key

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

创建 `.env` 文件并配置以下变量：

```env
# 数据库配置
DATABASE_URL=sqlite:///./fortune_telling.db

# JWT 配置
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OpenAI 配置
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo
OPENAI_ANALYSIS_MODEL=gpt-3.5-turbo

# 应用配置
APP_NAME=AI生辰八字算命系统
DEBUG=True
```

### 4. 启动应用

```bash
python run.py
```

或者使用 uvicorn 直接启动：

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### 5. 访问应用

- 主页: http://localhost:8000
- API 文档: http://localhost:8000/docs
- 交互式 API: http://localhost:8000/redoc

## 项目结构

```
AIFortuneTellingSystem/
├── main.py              # FastAPI 主应用
├── config.py            # 配置管理
├── database.py          # 数据库连接
├── models.py            # 数据模型
├── schemas.py           # Pydantic 模式
├── auth.py              # 认证模块
├── bazi_calculator.py   # 八字计算器
├── openai_service.py    # OpenAI 服务
├── run.py               # 启动脚本
├── requirements.txt     # 依赖包
├── README.md           # 项目说明
└── static/             # 静态文件
    ├── style.css       # 样式文件
    └── script.js       # JavaScript 文件
```

## API 接口

### 认证接口
- `POST /register` - 用户注册
- `POST /login` - 用户登录
- `GET /me` - 获取当前用户信息

### 算命接口
- `POST /calculate-bazi` - 计算生辰八字
- `POST /save-fortune-record` - 保存算命记录
- `GET /fortune-records` - 获取历史记录
- `GET /fortune-records/{id}` - 获取特定记录

## 八字计算原理

系统基于传统命理学原理计算生辰八字：

1. **年柱计算** - 根据出生年份计算天干地支
2. **月柱计算** - 根据年干和月份推算月柱
3. **日柱计算** - 基于公历日期计算日柱
4. **时柱计算** - 根据日干和时辰推算时柱

## AI 分析功能

系统集成 OpenAI GPT 模型，提供以下分析：

- 五行平衡分析
- 性格特点分析
- 事业运势分析
- 感情婚姻分析
- 健康运势分析
- 财运分析
- 总体运势建议

### 模型配置

系统支持灵活的模型配置：

- `OPENAI_MODEL` - 用于咨询建议功能的模型（默认：gpt-3.5-turbo）
- `OPENAI_ANALYSIS_MODEL` - 用于八字分析功能的模型（默认：gpt-3.5-turbo）

支持的模型示例：
- OpenAI官方：`gpt-3.5-turbo`, `gpt-4`, `gpt-4-turbo`
- 第三方兼容：`DeepSeek-V3`, `claude-3-sonnet` 等

## 部署说明

### 使用 Docker 部署

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["python", "run.py"]
```

### 生产环境配置

1. 使用 PostgreSQL 数据库
2. 配置 HTTPS
3. 设置环境变量
4. 使用 Gunicorn 或 Uvicorn 作为 WSGI 服务器

## 注意事项

1. 请确保 OpenAI API Key 有效且有足够额度
2. 生辰八字计算基于传统算法，仅供参考
3. AI 分析结果仅供娱乐，不应作为人生决策依据
4. 请妥善保管用户数据和隐私信息

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request 来改进项目。

## 联系方式

如有问题或建议，请通过 GitHub Issues 联系。
