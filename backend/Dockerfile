# 后端 Dockerfile
FROM python:3.9-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 复制源代码
COPY . .

# 转换换行符（兼容 Windows 和 Linux）并设置启动脚本权限
RUN sed -i 's/\r$//' start.sh && chmod +x start.sh

# 暴露端口
EXPOSE 8000

# 启动命令 - 先初始化数据库再启动服务
CMD ["bash", "start.sh"]
