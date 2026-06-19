"""
报表路由
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from ..database import get_db
from ..services.report_service import ReportService
from ..utils.security import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/reports", tags=["统计报表"])


@router.get("/monthly", response_model=dict, summary="获取月度报表")
async def get_monthly_report(
    year: int = Query(..., description="年份"),
    month: int = Query(..., ge=1, le=12, description="月份"),
    warehouse_id: Optional[int] = Query(None, description="仓库ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取月度报表"""
    report = ReportService.get_monthly_report(db, year, month, warehouse_id)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": report.model_dump()
    }


@router.get("/dashboard", response_model=dict, summary="获取仪表盘统计")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取仪表盘统计数据"""
    stats = ReportService.get_dashboard_stats(db)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": stats.model_dump()
    }
