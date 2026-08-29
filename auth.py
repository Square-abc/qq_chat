"""
认证工具：密码哈希、Token管理
"""
import bcrypt
import secrets
import time
from typing import Optional


# 内存Token存储（简单可靠，适合单机部署）
# token -> {"user_id": int, "expire": float}
TOKEN_STORE = {}


def hash_password(password: str) -> str:
    """对密码进行bcrypt哈希"""
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """验证密码是否正确"""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except Exception:
        return False


def generate_token(user_id: int) -> str:
    """为用户生成访问Token，有效期7天"""
    token = secrets.token_hex(32)
    TOKEN_STORE[token] = {
        "user_id": user_id,
        "expire": time.time() + 7 * 24 * 3600,  # 7天
    }
    return token


def get_user_from_token(token: str) -> Optional[int]:
    """从Token中获取用户ID，失效则返回None"""
    if not token or token not in TOKEN_STORE:
        return None
    info = TOKEN_STORE[token]
    if time.time() > info["expire"]:
        TOKEN_STORE.pop(token, None)
        return None
    return info["user_id"]


def delete_token(token: str):
    """删除Token（登出）"""
    TOKEN_STORE.pop(token, None)
