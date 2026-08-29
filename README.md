# QQ聊天系统

> 一个完整的、可异地部署的聊天系统：支持**数字账号注册登录**、**通过ID加好友**、**文字/图片/文件收发**。
> 后端 Python (FastAPI + WebSocket)，前端 纯 HTML/CSS/JS（单文件，无需构建）。

详细部署教程请看 **[DEPLOY.md](./DEPLOY.md)** 👈 **一天内必看**

---

## 🚀 快速开始（本机/局域网）

```bash
# 1. 安装 Python 3.9+

# 2. 安装依赖
pip install -r requirements.txt

# 3. 启动（自动初始化数据库）
python main.py

# 4. 浏览器打开
#    本机:  http://localhost:8000
#    局域网: http://你的IP:8000
```

## ✅ 运行测试（验证系统是否正常）

```bash
python test_system.py
```

---

## ✨ 功能清单

| 功能 | 说明 |
|------|------|
| 🔐 **注册登录** | 注册后系统自动分配**数字账号**（1, 2, 3...），用「账号 + 密码」登录 |
| 👥 **加好友** | 通过对方的**数字账号**搜索并添加 |
| 💬 **实时聊天** | WebSocket 双向通信，即时收发 |
| 📝 **文字消息** | 支持多行、回车发送 |
| 🖼️ **图片发送** | 点击图片按钮，自动预览 |
| 📎 **文件发送** | 支持任意文件上传下载（默认最大 100MB） |
| 🟢 **在线状态** | 实时显示好友在线/离线 |
| 💾 **消息存储** | 聊天记录持久化到 SQLite，重连可看历史 |
| 🔒 **密码安全** | bcrypt 哈希，不存明文 |

---

## 🌐 异地部署（广州 ↔ 深圳 真实场景）

👉 **重点看 [DEPLOY.md](./DEPLOY.md)**，里面有 3 种方案：

| 方案 | 适合场景 |
|------|----------|
| **方案一** | 两台电脑同一局域网（同一WiFi）— 最简单 |
| **方案二** | 云服务器（阿里云/腾讯云）— 真正的异地推荐 |
| **方案三** | 内网穿透（cpolar）— 没有公网IP时 |

---

## 📁 项目结构

```
qq_chat/
├── main.py              # 主应用：HTTP API + WebSocket
├── database.py          # 数据库模型（用户/好友/消息）
├── auth.py              # 认证（密码哈希 + Token）
├── manager.py           # WebSocket 连接管理
├── test_system.py       # 端到端测试脚本
├── requirements.txt     # Python 依赖
├── start.sh             # Linux/macOS 一键启动
├── start.bat            # Windows 一键启动
├── DEPLOY.md            # 📖 详细部署教程（必读）
├── static/
│   └── index.html       # 前端界面（单文件）
├── uploads/             # 上传文件目录（运行时自动创建）
└── chat.db              # SQLite 数据库（运行时自动创建）
```

---

## 🗄️ 数据库说明

- 默认数据库文件：`chat.db`（SQLite，零配置，开箱即用）
- 可通过环境变量自定义路径：
  ```bash
  export DATABASE_URL="sqlite:////var/data/chat.db"
  python main.py
  ```

---

🎉 **祝你部署顺利，一天搞定！**
