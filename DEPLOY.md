# QQ聊天系统 - 部署教程

> 🎯 **目标**：让广东A（比如广州）和广东B（比如深圳）**真的能互相聊天、发文件、发图片**
> ⏱️ **预计耗时**：30~60 分钟
> 📦 **技术**：Python + FastAPI + WebSocket + SQLite

---

## 📋 目录

- [方案选择](#方案选择)
- [方案一：一台电脑当服务器（最简单，推荐先试）](#方案一一台电脑当服务器最简单推荐先试)
- [方案二：云服务器部署（正式，异地最佳）](#方案二云服务器部署正式异地最佳)
- [方案三：内网穿透（没有公网IP时用）](#方案三内网穿透没有公网ip时用)
- [使用说明](#使用说明)
- [常见问题](#常见问题)

---

## 方案选择

| 方案 | 难度 | 适合场景 | 需要的资源 |
|------|------|----------|------------|
| **方案一：一台电脑当服务器** | ⭐ 最简单 | 两人都在**同一局域网**（同一WiFi/同一公司网络） | 任意一台电脑 |
| **方案二：云服务器** | ⭐⭐ 推荐 | 真正的**异地**（广州↔深圳，跨网络） | 一台云服务器（最低配即可，约50元/月） |
| **方案三：内网穿透** | ⭐⭐⭐ | 没有云服务器，但其中一人有**公网IP**或愿意用穿透工具 | 一台电脑 + cpolar/frp |

> 💡 **判断标准**：如果两台电脑连的是**同一个路由器**，用方案一。如果一台在广州一台在深圳各自家里的WiFi，必须用**方案二或方案三**。

---

## 方案一：一台电脑当服务器（最简单，推荐先试）

> 适合：两台电脑连同一个WiFi/同一局域网

### 步骤 1：准备环境

**两台电脑都要做：**

1. 安装 Python 3.9+ 👉 https://www.python.org/downloads/
   - 安装时勾选 **"Add Python to PATH"**
2. 验证安装成功：
   ```bash
   python --version
   ```

### 步骤 2：部署服务端（任选一台电脑）

把这整个 `qq_chat` 文件夹复制到**那台当服务器的电脑**上。

**Windows：**
```cmd
cd qq_chat
start.bat
```

**Linux / macOS：**
```bash
cd qq_chat
chmod +x start.sh
./start.sh
```

看到类似 `Uvicorn running on http://0.0.0.0:8000` 就成功了。

### 步骤 3：获取服务器IP

在**服务器那台电脑**上执行：

- **Windows**：打开 cmd，输入 `ipconfig`，找 `IPv4 地址`（通常是 `192.168.x.x`）
- **macOS/Linux**：终端输入 `ifconfig` 或 `ip addr`

记下来，比如 `192.168.1.100`

### 步骤 4：两台电脑都打开浏览器

- 服务器电脑打开：`http://localhost:8000`
- 另一台电脑打开：`http://192.168.1.100:8000`（换成步骤3的IP）

> ⚠️ 如果打不开，检查服务器电脑的**防火墙**，放行 8000 端口。

### 步骤 5：注册 & 加好友 & 聊天

1. **电脑A**：点击「注册」，昵称随便写（如 `小明`），密码 `1234`
   - ✅ 注册成功会显示你的**数字账号**（如 `1`），**务必记住！**
2. **电脑B**：同样注册（如 `小红`），得到账号（如 `2`）
3. **电脑A**：在搜索框输入 `2`（电脑B的账号）→ 点击「添加好友」→ 确认
4. 点击好友头像 → 开始聊天！

✅ 现在可以发**文字、图片、文件**了。

---

## 方案二：云服务器部署（正式，异地最佳）

> 适合：真正的异地（广州↔深圳，不同网络）

### 步骤 1：买一台云服务器

任意一家都行（以下任选其一）：
- **阿里云**：https://www.aliyun.com （轻量应用服务器，约 50~100元/月）
- **腾讯云**：https://cloud.tencent.com （轻量服务器，新人常免费试用）
- **华为云**：https://www.huaweicloud.com

**推荐配置：**
- 镜像：**Ubuntu 22.04 LTS**
- CPU/内存：**1核2G**（足够几十人同时聊天）
- 带宽：**1~3 Mbps**（文字聊天够用，文件传输建议5Mbps+）

### 步骤 2：连接服务器

**Windows 用户**：下载 [PuTTY](https://www.putty.org/) 或直接使用 **XShell**
**macOS/Linux 用户**：直接用终端

```bash
ssh root@你的服务器公网IP
```

输入密码登录。

### 步骤 3：在服务器上部署

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装 Python 和必要工具
sudo apt install -y python3 python3-pip python3-venv git

# 创建工作目录
mkdir -p /opt/qqchat
cd /opt/qqchat

# 上传项目文件（用 scp 或 git）
# 方式A：如果有git，直接 clone 你的仓库
# 方式B：用 scp 把 qq_chat 文件夹传上去（推荐新手）
```

**用 scp 上传（在你自己电脑的终端执行，不是服务器）：**

```bash
# 假设你的项目在 ~/qq_chat
scp -r ~/qq_chat/* root@你的服务器公网IP:/opt/qqchat/
```

**或者用 git（更方便）：**
把你项目先传到 GitHub/Gitee，然后在服务器上：
```bash
git clone 你的仓库地址 /opt/qqchat
cd /opt/qqchat
```

### 步骤 4：安装依赖并启动

```bash
cd /opt/qqchat
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
mkdir -p uploads static
python3 -c "import database; database.init_db()"
```

**测试运行（前台）：**
```bash
python3 main.py
```
看到 `Uvicorn running on http://0.0.0.0:8000` 说明成功，按 `Ctrl+C` 停掉。

### 步骤 5：后台运行（用 systemd，推荐）

```bash
sudo tee /etc/systemd/system/qqchat.service > /dev/null <<EOF
[Unit]
Description=QQ Chat Server
After=network.target

[Service]
Type=simple
WorkingDirectory=/opt/qqchat
ExecStart=/opt/qqchat/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
User=root

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl start qqchat
sudo systemctl enable qqchat
```

查看状态：`sudo systemctl status qqchat`

### 步骤 6：开放防火墙端口

**云服务器安全组**（在云厂商控制台操作）：
- 入方向规则：放行 **TCP 8000** 端口，来源 `0.0.0.0/0`

**服务器本机防火墙：**
```bash
sudo ufw allow 8000
```

### 步骤 7：广州/深圳各自打开浏览器

- 广州电脑：`http://你的服务器公网IP:8000`
- 深圳电脑：`http://你的服务器公网IP:8000`

然后和方案一的步骤5一样：**注册 → 记账号 → 加好友 → 聊天**

✅ 异地文字/图片/文件全部搞定！

---

## 方案三：内网穿透（没有公网IP时用）

> 如果你不想买云服务器，可以用 **cpolar** 把家里电脑的 8000 端口映射到公网

### 使用 cpolar（免费额度够用）

1. 注册账号：https://www.cpolar.com/
2. 在**服务器电脑**（家里那台）下载安装 cpolar
3. 创建隧道：
   - 本地地址：`127.0.0.1:8000`
   - 隧道协议：HTTP 或 TCP
4. 启动后 cpolar 会给你一个**公网地址**，如 `https://xxx.cpolar.cn`
5. 异地电脑用这个地址访问即可

> ⚠️ 免费版地址会变化，重启后需要重新获取。稳定使用建议升级或买云服务器。

---

## 使用说明

### 注册 & 登录
1. 打开网页 → 点击「注册」
2. 输入昵称和密码 → 注册成功
3. **记住系统分配的数字账号**（如 `1`、`2`、`3`...）
4. 用「账号 + 密码」登录

### 添加好友
1. 在左侧搜索框输入**对方的数字账号**
2. 点击「添加好友」→ 确认
3. 对方出现在好友列表

### 聊天
- **文字**：直接在输入框打字，回车发送
- **图片**：点 🖼️ 按钮选择图片，自动上传并显示预览
- **文件**：点 📎 按钮选择任意文件，发送后对方可下载
- **在线状态**：好友头像下方绿点=在线，灰点=离线

### 数据存储
- 所有聊天记录保存在 `chat.db`（SQLite数据库）
- 上传的文件保存在 `uploads/` 目录
- 可以随时备份这两个文件夹

---

## 常见问题

### Q1：浏览器打不开网页？
- ✅ 确认服务器程序正在运行（看到 Uvicorn running）
- ✅ 确认IP地址正确
- ✅ 确认端口8000已放行（防火墙 + 安全组）
- ✅ 试试 `http://IP:8000` 而不是 `https`

### Q2：WebSocket 连不上 / 一直重连？
- 如果使用 Nginx 反向代理，需要配置 WebSocket 升级：
  ```nginx
  location /ws {
      proxy_pass http://127.0.0.1:8000;
      proxy_http_version 1.1;
      proxy_set_header Upgrade $http_upgrade;
      proxy_set_header Connection "upgrade";
  }
  ```
- 如果用了 HTTPS，前端 WebSocket 会自动用 WSS，确保证书有效

### Q3：文件太大传不了？
- 默认限制 100MB，可在 `main.py` 修改 `MAX_FILE_SIZE`

### Q4：想用域名访问？
- 买域名 → 解析到服务器IP → Nginx 反向代理 → 免费SSL证书（Let's Encrypt）

### Q5：多人同时使用会卡吗？
- 1核2G 服务器轻松支持 **50~100 人**同时在线聊天
- 文件传输走的是HTTP，不占用WebSocket通道

---

## 项目结构

```
qq_chat/
├── main.py              # 主应用：HTTP API + WebSocket
├── database.py          # 数据库模型（用户/好友/消息）
├── auth.py              # 认证（密码哈希 + Token）
├── manager.py           # WebSocket连接管理
├── requirements.txt     # Python依赖
├── start.sh             # Linux/macOS 启动脚本
├── start.bat            # Windows 启动脚本
├── static/
│   └── index.html       # 前端界面（单文件，含全部CSS/JS）
├── uploads/             # 上传的文件存放目录
└── chat.db              # SQLite数据库（运行后自动生成）
```

---

## 技术要点

| 功能 | 实现方式 |
|------|----------|
| 数字账号 | 数据库自增ID（`autoincrement`） |
| 密码安全 | bcrypt 哈希，不存明文 |
| 登录状态 | Token（内存存储，有效期7天） |
| 实时通信 | WebSocket（双向推送） |
| 好友系统 | 双向关系表 |
| 消息存储 | SQLite + SQLAlchemy |
| 文件传输 | HTTP分块上传（1MB/chunk） |

---

🎉 **祝你部署顺利！有问题随时反馈。**
