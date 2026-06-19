"""
仓储管理系统 - FastAPI 主入口
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from .config import APP_NAME, APP_VERSION, DEBUG
from .database import engine, Base
from .utils.exceptions import (
    BusinessException,
    business_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    global_exception_handler
)
from .routers import (
    auth_router,
    user_router,
    warehouse_router,
    material_router,
    category_router,
    unit_router,
    stock_router,
    stock_in_router,
    stock_out_router,
    report_router
)

# 创建应用
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="中小型企业仓储管理系统API",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册异常处理器
app.add_exception_handler(BusinessException, business_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)

# 注册路由
app.include_router(auth_router)
app.include_router(user_router)
app.include_router(warehouse_router)
app.include_router(material_router)
app.include_router(category_router)
app.include_router(unit_router)
app.include_router(stock_router)
app.include_router(stock_in_router)
app.include_router(stock_out_router)
app.include_router(report_router)


@app.get("/", summary="健康检查")
async def health_check():
    """健康检查接口"""
    return {
        "code": 200,
        "message": "服务运行正常",
        "data": {
            "name": APP_NAME,
            "version": APP_VERSION,
            "status": "running"
        }
    }


@app.get("/api/health", summary="API健康检查")
async def api_health_check():
    """API健康检查接口"""
    return {
        "code": 200,
        "message": "API服务运行正常",
        "data": {
            "name": APP_NAME,
            "version": APP_VERSION,
            "status": "running"
        }
    }
