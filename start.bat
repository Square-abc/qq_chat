@echo off
chcp 65001 >nul
title QQ聊天系统

echo ==========================================
echo   QQ聊天系统 - Windows 启动脚本
echo ==========================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到 python，请先安装 Python 3.9+
    pause
    exit /b 1
)

REM 创建虚拟环境
if not exist "venv" (
    echo [信息] 创建虚拟环境...
    python -m venv venv
)

REM 激活虚拟环境
call venv\Scripts\activate.bat

REM 安装依赖
echo [信息] 安装依赖...
python -m pip install --upgrade pip
pip install -r requirements.txt

REM 创建目录
if not exist "uploads" mkdir uploads
if not exist "static" mkdir static

REM 初始化数据库
echo [信息] 初始化数据库...
python -c "import database; database.init_db()"

echo.
echo [成功] 启动完成！
echo [访问] http://localhost:8000
echo.

python main.py
pause
