#!/bin/bash
# 一键启动脚本
set -e

echo "=========================================="
echo "  QQ聊天系统 - 启动脚本"
echo "=========================================="

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 python3，请先安装 Python 3.9+"
    exit 1
fi

# 创建虚拟环境（推荐）
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

# 激活虚拟环境
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 创建必要目录
mkdir -p uploads static

# 初始化数据库
echo "🗄️  初始化数据库..."
python3 -c "import database; database.init_db()"

# 启动服务
echo ""
echo "✅ 启动完成！"
echo "🌐 访问: http://localhost:8000"
echo "🌐 局域网访问: http://$(hostname -I | awk '{print $1}'):8000"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

python3 main.py
