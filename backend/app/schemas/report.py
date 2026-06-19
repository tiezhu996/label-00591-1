"""
报表相关模式
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


class MonthlyReportQuery(BaseModel):
    """月报查询参数"""
    year: int
    month: int
    warehouse_id: Optional[int] = None


class MaterialSummary(BaseModel):
    """物料汇总"""
    material_id: int
    material_code: str
    material_name: str
    specification: Optional[str] = None
    unit_name: Optional[str] = None
    quantity: int
    amount: Decimal


class MonthlyStockInSummary(BaseModel):
    """月入库汇总"""
    total_records: int
    total_quantity: int
    total_amount: Decimal
    items: List[MaterialSummary]


class MonthlyStockOutSummary(BaseModel):
    """月出库汇总"""
    total_records: int
    total_quantity: int
    total_amount: Decimal
    items: List[MaterialSummary]


class CurrentStockSummary(BaseModel):
    """当前库存汇总"""
    warehouse_id: int
    warehouse_name: str
    total_items: int
    total_quantity: int
    total_amount: Decimal


class MonthlyReport(BaseModel):
    """月度报表"""
    year: int
    month: int
    warehouse_id: Optional[int] = None
    warehouse_name: Optional[str] = None
    stock_in_summary: MonthlyStockInSummary
    stock_out_summary: MonthlyStockOutSummary
    current_stock: List[CurrentStockSummary]
    generated_at: datetime


class DashboardStats(BaseModel):
    """仪表盘统计"""
    total_warehouses: int
    total_materials: int
    total_stock_value: Decimal
    today_stock_in: int
    today_stock_out: int
    low_stock_count: int
    recent_stock_in: List[dict]
    recent_stock_out: List[dict]
