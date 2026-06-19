"""
应用配置模块
"""
import os
from datetime import timedelta

# 数据库配置
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./app.db")

# JWT 配置
SECRET_KEY = os.getenv("SECRET_KEY", "warehouse-management-system-secret-key-2024")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24小时

# 应用配置
APP_NAME = "仓储管理系统"
APP_VERSION = "1.0.0"
DEBUG = os.getenv("DEBUG", "False").lower() == "true"
