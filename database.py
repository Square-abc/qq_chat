"""
数据库模型定义
用户表、好友关系表、消息记录表
"""
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, Text, ForeignKey, Table
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from datetime import datetime

# 数据库文件：部署到 Render 等平台时，用绝对路径存放，避免工作目录混乱导致找不到 db
# 可通过环境变量 DATABASE_URL 覆盖（例如换成 Postgres）
import os
_default_db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat.db")
DATABASE_URL = os.environ.get("DATABASE_URL", f"sqlite:///{_default_db_path}")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)


# 好友关系表（多对多中间表）
friendship = Table(
    "friendships",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("friend_id", Integer, ForeignKey("users.id"), primary_key=True),
    Column("created_at", DateTime, default=datetime.now),
)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)  # 自增ID，也就是登录号码
    username = Column(String(50), unique=True, nullable=False)   # 昵称
    password_hash = Column(String(200), nullable=False)          # 密码哈希
    avatar = Column(String(10), default="🙂")                    # 头像emoji
    signature = Column(String(200), default="这个人很懒，什么都没写")  # 个性签名
    online = Column(Boolean, default=False)                      # 是否在线
    created_at = Column(DateTime, default=datetime.now)

    # 好友关系
    friends = relationship(
        "User",
        secondary=friendship,
        primaryjoin=id == friendship.c.user_id,
        secondaryjoin=id == friendship.c.friend_id,
        backref="friend_of",
    )


class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    from_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    to_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content_type = Column(String(20), default="text")  # text / image / file
    content = Column(Text)                              # 文本内容 或 文件JSON信息
    file_url = Column(String(500))                      # 文件下载URL
    file_name = Column(String(200))                     # 原始文件名
    file_size = Column(Integer)                         # 文件大小
    read_status = Column(Boolean, default=False)        # 是否已读
    created_at = Column(DateTime, default=datetime.now)


def init_db():
    """初始化数据库，创建所有表"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
