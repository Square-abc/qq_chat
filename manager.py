"""
WebSocket连接管理器
负责在线用户管理、消息推送
"""
import json
from typing import Dict, Set
from fastapi import WebSocket


class ConnectionManager:
    """管理所有在线用户的WebSocket连接"""

    def __init__(self):
        # user_id -> WebSocket
        self.connections: Dict[int, WebSocket] = {}
        # 存储每个连接的用户名（用于显示）
        self.user_names: Dict[int, str] = {}

    async def connect(self, user_id: int, username: str, websocket: WebSocket):
        await websocket.accept()
        self.connections[user_id] = websocket
        self.user_names[user_id] = username

    def disconnect(self, user_id: int):
        self.connections.pop(user_id, None)
        self.user_names.pop(user_id, None)

    async def send_to_user(self, user_id: int, data: dict):
        """向指定用户发送消息"""
        ws = self.connections.get(user_id)
        if ws:
            try:
                await ws.send_text(json.dumps(data, ensure_ascii=False))
                return True
            except Exception:
                self.disconnect(user_id)
        return False

    async def broadcast_online_status(self, user_ids: list, online: bool, user_id: int, username: str):
        """向指定用户列表广播在线状态变化"""
        status_data = {
            "type": "online_status",
            "user_id": user_id,
            "username": username,
            "online": online,
        }
        for uid in user_ids:
            await self.send_to_user(uid, status_data)

    def get_online_users(self) -> Set[int]:
        return set(self.connections.keys())


# 全局单例
manager = ConnectionManager()
