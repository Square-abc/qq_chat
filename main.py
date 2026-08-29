"""
主应用：HTTP API + WebSocket 实时通信
"""
import os
import uuid
import json
from pathlib import Path
from datetime import datetime

from fastapi import FastAPI, HTTPException, UploadFile, File, Depends, Header
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from sqlalchemy.orm import Session

import database
import auth
import manager
from database import get_db, User, Message, friendship

# ============ 应用初始化 ============
app = FastAPI(title="QQ聊天系统", version="1.0.0")
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB

# 前端静态文件（如果static目录存在就挂载）
if Path("static").exists():
    app.mount("/static", StaticFiles(directory="static"), name="static")


# ============ 依赖：从Token获取当前用户 ============
def get_current_user(
    authorization: str = Header(None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "未登录")
    token = authorization[7:]
    user_id = auth.get_user_from_token(token)
    if not user_id:
        raise HTTPException(401, "Token已失效，请重新登录")
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(401, "用户不存在")
    return user


# ============ 认证接口 ============
@app.post("/api/register")
async def register(username: str, password: str, db: Session = Depends(get_db)):
    """注册：自动分配自增ID号码"""
    if not username or not password:
        raise HTTPException(400, "用户名和密码不能为空")
    if len(password) < 4:
        raise HTTPException(400, "密码至少4位")
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(400, "用户名已存在")

    user = User(
        username=username,
        password_hash=auth.hash_password(password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "ok": True,
        "message": "注册成功",
        "user_id": user.id,  # 系统分配的数字ID
        "username": user.username,
    }


@app.post("/api/login")
async def login(user_id: int, password: str, db: Session = Depends(get_db)):
    """登录：通过数字ID + 密码"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(400, "账号不存在")
    if not auth.verify_password(password, user.password_hash):
        raise HTTPException(400, "密码错误")

    token = auth.generate_token(user.id)
    user.online = True
    db.commit()

    return {
        "ok": True,
        "message": "登录成功",
        "token": token,
        "user": {
            "id": user.id,
            "username": user.username,
            "avatar": user.avatar,
            "signature": user.signature,
        },
    }


@app.post("/api/logout")
async def logout(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """登出"""
    # 从请求头拿token
    current_user.online = False
    db.commit()
    # 注意：这里需要在路由里处理token，见下方login路由的token存储
    return {"ok": True}


# ============ 用户接口 ============
@app.get("/api/user/{user_id}")
async def get_user_info(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """通过数字ID查找用户信息（用于加好友）"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "用户不存在")
    return {
        "id": user.id,
        "username": user.username,
        "avatar": user.avatar,
        "signature": user.signature,
        "online": user.id in manager.manager.connections,
    }


@app.get("/api/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """获取当前登录用户信息"""
    return {
        "id": current_user.id,
        "username": current_user.username,
        "avatar": current_user.avatar,
        "signature": current_user.signature,
        "online": current_user.id in manager.manager.connections,
    }


# ============ 好友接口 ============
@app.post("/api/friends/add")
async def add_friend(
    friend_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """通过数字ID添加好友"""
    if friend_id == current_user.id:
        raise HTTPException(400, "不能添加自己为好友")
    friend = db.query(User).filter(User.id == friend_id).first()
    if not friend:
        raise HTTPException(404, "用户不存在")

    # 检查是否已好友
    existing = db.execute(
        friendship.select().where(
            (friendship.c.user_id == current_user.id) &
            (friendship.c.friend_id == friend_id)
        )
    ).first()
    if existing:
        raise HTTPException(400, "已经是好友了")

    # 双向添加
    db.execute(friendship.insert().values(user_id=current_user.id, friend_id=friend_id))
    db.execute(friendship.insert().values(user_id=friend_id, friend_id=current_user.id))
    db.commit()

    return {
        "ok": True,
        "message": f"已添加 {friend.username} 为好友",
        "friend": {
            "id": friend.id,
            "username": friend.username,
            "avatar": friend.avatar,
            "signature": friend.signature,
        },
    }


@app.get("/api/friends")
async def get_friends(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取好友列表"""
    online_ids = manager.manager.connections.keys()
    friends_data = []
    for f in current_user.friends:
        friends_data.append({
            "id": f.id,
            "username": f.username,
            "avatar": f.avatar,
            "signature": f.signature,
            "online": f.id in online_ids,
        })
    return {"friends": friends_data}


# ============ 消息接口 ============
@app.get("/api/messages/{friend_id}")
async def get_messages(
    friend_id: int,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取与某好友的聊天记录"""
    messages = db.query(Message).filter(
        ((Message.from_id == current_user.id) & (Message.to_id == friend_id)) |
        ((Message.from_id == friend_id) & (Message.to_id == current_user.id))
    ).order_by(Message.id.desc()).limit(limit).all()

    # 标记为已读
    db.query(Message).filter(
        (Message.from_id == friend_id) & (Message.to_id == current_user.id) & (Message.read_status == False)
    ).update({"read_status": True})
    db.commit()

    result = []
    for msg in reversed(messages):
        result.append({
            "id": msg.id,
            "from_id": msg.from_id,
            "to_id": msg.to_id,
            "content_type": msg.content_type,
            "content": msg.content,
            "file_url": msg.file_url,
            "file_name": msg.file_name,
            "file_size": msg.file_size,
            "created_at": msg.created_at.strftime("%Y-%m-%d %H:%M:%S"),
        })
    return {"messages": result}


# ============ 文件上传 ============
@app.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传文件（图片/任意文件）"""
    file_id = str(uuid.uuid4())
    ext = Path(file.filename).suffix
    save_name = f"{file_id}{ext}"
    save_path = UPLOAD_DIR / save_name

    size = 0
    with open(save_path, "wb") as f:
        while chunk := await file.read(1024 * 1024):
            size += len(chunk)
            if size > MAX_FILE_SIZE:
                save_path.unlink()
                raise HTTPException(413, "文件太大，最大100MB")
            f.write(chunk)

    file_url = f"/api/download/{save_name}"
    is_image = ext.lower() in [".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"]

    return {
        "ok": True,
        "file_id": file_id,
        "filename": file.filename,
        "ext": ext,
        "size": size,
        "url": file_url,
        "is_image": is_image,
    }


@app.get("/api/download/{filename}")
async def download(filename: str):
    """下载文件"""
    path = UPLOAD_DIR / filename
    if not path.exists():
        raise HTTPException(404, "文件不存在")
    return FileResponse(path, filename=filename)


# ============ 保存消息到数据库 ============
def save_message(db: Session, from_id: int, to_id: int, content_type: str, content: str = None, file_url: str = None, file_name: str = None, file_size: int = None):
    """保存消息到数据库"""
    msg = Message(
        from_id=from_id,
        to_id=to_id,
        content_type=content_type,
        content=content,
        file_url=file_url,
        file_name=file_name,
        file_size=file_size,
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg


# ============ WebSocket 实时通信 ============
@app.websocket("/ws")
async def websocket_endpoint(websocket, db: Session = Depends(get_db)):
    """WebSocket连接：需要先发送认证消息"""
    await websocket.accept()

    # 等待认证
    try:
        auth_msg = await websocket.receive_text()
        auth_data = json.loads(auth_msg)
        token = auth_data.get("token")
        user_id = auth.get_user_from_token(token)
        if not user_id:
            await websocket.send_text(json.dumps({"type": "error", "message": "认证失败"}))
            await websocket.close()
            return

        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            await websocket.send_text(json.dumps({"type": "error", "message": "用户不存在"}))
            await websocket.close()
            return

        # 标记为在线
        user.online = True
        db.commit()

        await manager.manager.connect(user_id, user.username, websocket)

        # 通知好友上线（通过数据库查询好友）
        # 简单处理：广播给所有在线用户
        for online_uid in list(manager.manager.connections.keys()):
            if online_uid != user_id:
                await manager.manager.send_to_user(online_uid, {
                    "type": "online_status",
                    "user_id": user_id,
                    "username": user.username,
                    "online": True,
                })

        # 发送认证成功
        await websocket.send_text(json.dumps({
            "type": "auth_success",
            "user": {
                "id": user.id,
                "username": user.username,
                "avatar": user.avatar,
            },
        }))

        # 监听消息
        while True:
            raw = await websocket.receive_text()
            data = json.loads(raw)

            if data["type"] == "text":
                to_id = int(data["to"])
                content = data.get("content", "")
                # 保存消息
                save_message(db, user_id, to_id, "text", content=content)
                # 推送给对方
                await manager.manager.send_to_user(to_id, {
                    "type": "text",
                    "from_id": user_id,
                    "from_name": user.username,
                    "content": content,
                    "time": datetime.now().strftime("%H:%M"),
                })

            elif data["type"] == "file":
                to_id = int(data["to"])
                file_info = {
                    "type": "file",
                    "from_id": user_id,
                    "from_name": user.username,
                    "filename": data["filename"],
                    "url": data["url"],
                    "size": data.get("size"),
                    "is_image": data.get("is_image", False),
                    "time": datetime.now().strftime("%H:%M"),
                }
                # 保存消息
                save_message(
                    db, user_id, to_id, "file",
                    file_url=data["url"],
                    file_name=data["filename"],
                    file_size=data.get("size"),
                )
                # 推送给对方
                await manager.manager.send_to_user(to_id, file_info)

            elif data["type"] == "typing":
                to_id = int(data["to"])
                await manager.manager.send_to_user(to_id, {
                    "type": "typing",
                    "from_id": user_id,
                    "from_name": user.username,
                })

    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        # 清理
        if 'user_id' in locals():
            manager.manager.disconnect(user_id)
            user = db.query(User).filter(User.id == user_id).first()
            if user:
                user.online = False
                db.commit()
            # 通知其他人下线
            for online_uid in list(manager.manager.connections.keys()):
                if online_uid != user_id:
                    await manager.manager.send_to_user(online_uid, {
                        "type": "online_status",
                        "user_id": user_id,
                        "username": user.username if user else "",
                        "online": False,
                    })


# ============ 健康检查（保活用，Render 防止 15 分钟休眠）============
@app.get("/healthz")
async def healthz():
    return {"ok": True}


# ============ 首页 ============
@app.get("/")
async def index():
    """返回前端页面"""
    static_file = Path("static/index.html")
    if static_file.exists():
        return FileResponse(static_file)
    return JSONResponse({"message": "请先创建 static/index.html 前端文件", "status": "ok"})


# ============ 启动初始化 ============
@app.on_event("startup")
async def startup():
    database.init_db()
    print("✅ 数据库初始化完成")
    print("✅ 服务器启动成功！")


if __name__ == "__main__":
    database.init_db()
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=False)
