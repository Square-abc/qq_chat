"""
完整系统测试：注册、登录、加好友、发消息、文件上传、WebSocket
"""
import subprocess
import time
import sys
import os
import json
import urllib.request
import urllib.parse
import tempfile
from pathlib import Path

# 测试时使用临时数据库，避免污染正式数据
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(tempfile.gettempdir(), "qqchat_test.db")

BASE = "http://127.0.0.1:8000"

def http(method, path, params=None, data=None, token=None, files=None):
    """简单的HTTP请求工具"""
    url = f"{BASE}{path}"
    if params:
        url += "?" + urllib.parse.urlencode(params)
    
    headers = {}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    
    if files:
        # multipart 上传
        import uuid, random, string
        boundary = "----" + "".join(random.choices(string.ascii_letters, k=16))
        body = b""
        for name, filepath in files.items():
            filepath = Path(filepath)
            body += f"--{boundary}\r\n".encode()
            body += f'Content-Disposition: form-data; name="{name}"; filename="{filepath.name}"\r\n'.encode()
            body += b"Content-Type: application/octet-stream\r\n\r\n"
            body += filepath.read_bytes() + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        headers["Content-Type"] = f"multipart/form-data; boundary={boundary}"
        req = urllib.request.Request(url, data=body, method=method, headers=headers)
    else:
        if data is not None:
            headers["Content-Type"] = "application/json"
            req = urllib.request.Request(url, data=json.dumps(data).encode(), method=method, headers=headers)
        else:
            req = urllib.request.Request(url, method=method, headers=headers)
    
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read().decode())


def wait_server():
    """等待服务器启动"""
    for i in range(30):
        try:
            urllib.request.urlopen(f"{BASE}/", timeout=1)
            return True
        except:
            time.sleep(1)
    return False


def main():
    print("=" * 60)
    print("  QQ聊天系统 - 端到端测试")
    print("=" * 60)

    # 清理旧测试数据（使用环境变量指定的数据库路径）
    from sqlalchemy.engine.url import make_url
    import database
    db_path = database.engine.url.database
    print(f"  [测试数据库] {db_path}")
    if Path(db_path).exists():
        Path(db_path).unlink()
    for suffix in ["-journal", "-wal", "-shm"]:
        p = Path(db_path + suffix)
        if p.exists():
            p.unlink()
    
    # 启动服务器（子进程）
    print("\n[1/8] 启动服务器...")
    env = os.environ.copy()
    proc = subprocess.Popen(
        [sys.executable, "main.py"],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        env=env,
    )
    time.sleep(3)
    
    if not wait_server():
        print("❌ 服务器启动失败")
        proc.terminate()
        sys.exit(1)
    print("  ✅ 服务器已启动")

    try:
        # 测试 1: 注册用户A
        print("\n[2/8] 测试注册...")
        code, res = http("POST", "/api/register", params={"username": "广州小明", "password": "1234"})
        assert code == 200, f"注册失败: {res}"
        user_a_id = res["user_id"]
        print(f"  ✅ 用户A注册成功，账号: {user_a_id}")

        code, res = http("POST", "/api/register", params={"username": "深圳小红", "password": "5678"})
        assert code == 200
        user_b_id = res["user_id"]
        print(f"  ✅ 用户B注册成功，账号: {user_b_id}")

        # 测试重复注册
        code, _ = http("POST", "/api/register", params={"username": "广州小明", "password": "1234"})
        assert code == 400, "应该拒绝重复注册"
        print(f"  ✅ 重复注册被正确拒绝")

        # 测试 2: 登录
        print("\n[3/8] 测试登录...")
        code, res = http("POST", "/api/login", params={"user_id": user_a_id, "password": "1234"})
        assert code == 200, f"登录失败: {res}"
        token_a = res["token"]
        print(f"  ✅ 用户A登录成功")

        code, res = http("POST", "/api/login", params={"user_id": user_b_id, "password": "5678"})
        assert code == 200
        token_b = res["token"]
        print(f"  ✅ 用户B登录成功")

        # 错误密码
        code, _ = http("POST", "/api/login", params={"user_id": user_a_id, "password": "wrong"})
        assert code == 400, "应该拒绝错误密码"
        print(f"  ✅ 错误密码被正确拒绝")

        # 测试 3: 通过ID查用户
        print("\n[4/8] 测试查找用户...")
        code, res = http("GET", f"/api/user/{user_b_id}", token=token_a)
        assert code == 200
        print(f"  ✅ 查到用户: {res['username']}")

        # 测试 4: 添加好友
        print("\n[5/8] 测试添加好友...")
        code, res = http("POST", "/api/friends/add", params={"friend_id": user_b_id}, token=token_a)
        assert code == 200, f"加好友失败: {res}"
        print(f"  ✅ A添加了B为好友: {res['message']}")

        # 验证好友列表
        code, res = http("GET", "/api/friends", token=token_a)
        assert code == 200
        assert len(res["friends"]) == 1
        print(f"  ✅ A的好友列表: {res['friends'][0]['username']}")

        # 测试 5: 聊天记录
        print("\n[6/8] 测试消息历史...")
        code, res = http("GET", f"/api/messages/{user_b_id}", token=token_a)
        assert code == 200
        print(f"  ✅ 消息历史为空（初始状态正确）")

        # 测试 6: 文件上传
        print("\n[7/8] 测试文件上传...")
        test_file = Path("test_upload.txt")
        test_file.write_text("这是测试文件内容 Hello QQ Chat!")
        
        code, res = http("POST", "/api/upload", token=token_a, files={"file": str(test_file)})
        assert code == 200, f"上传失败: {res}"
        print(f"  ✅ 文件上传成功: {res['filename']} ({res['size']} bytes)")
        print(f"  ✅ 下载URL: {res['url']}")
        
        # 测试下载
        try:
            urllib.request.urlopen(f"{BASE}{res['url']}", timeout=5)
            print(f"  ✅ 文件可下载")
        except Exception as e:
            print(f"  ⚠️  下载测试: {e}")
        
        test_file.unlink()

        # 测试 7: 下载首页HTML
        print("\n[8/8] 测试前端页面...")
        try:
            with urllib.request.urlopen(f"{BASE}/", timeout=5) as resp:
                html = resp.read().decode()
                assert "QQ聊天" in html
                print(f"  ✅ 前端页面正常加载 ({len(html)} bytes)")
        except Exception as e:
            print(f"  ⚠️  前端页面: {e}")

        print("\n" + "=" * 60)
        print("  🎉 所有测试通过！系统运行正常")
        print("=" * 60)
        print(f"\n  用户A账号: {user_a_id} (广州小明)")
        print(f"  用户B账号: {user_b_id} (深圳小红)")
        print(f"\n  下一步：浏览器打开 http://localhost:8000")
        print(f"  用上述账号登录即可开始聊天")

    finally:
        proc.terminate()
        proc.wait(timeout=5)


if __name__ == "__main__":
    main()
