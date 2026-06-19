"""
路由模块
"""
from .auth import router as auth_router
from .user import router as user_router
from .warehouse import router as warehouse_router
from .material import router as material_router
from .category import router as category_router
from .unit import router as unit_router
from .stock import router as stock_router
from .stock_in import router as stock_in_router
from .stock_out import router as stock_out_router
from .report import router as report_router

__all__ = [
    "auth_router",
    "user_router",
    "warehouse_router",
    "material_router",
    "category_router",
    "unit_router",
    "stock_router",
    "stock_in_router",
    "stock_out_router",
    "report_router"
]
