#!/bin/bash
# 启动脚本

echo "正在初始化数据库..."
python init_db.py

echo "正在启动后端服务..."
uvicorn app.main:app --host 0.0.0.0 --port 8000
