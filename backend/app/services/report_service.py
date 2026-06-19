"""
报表服务
"""
from sqlalchemy.orm import Session
from sqlalchemy import func, extract, and_
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from ..models.stock import Stock, StockInRecord, StockInItem, StockOutRecord, StockOutItem
from ..models.material import Material, MeasureUnit
from ..models.warehouse import Warehouse
from ..schemas.report import (
    MonthlyReport, MonthlyStockInSummary, MonthlyStockOutSummary,
    CurrentStockSummary, MaterialSummary, DashboardStats
)
from .stock_service import StockService, StockInService, StockOutService
from .warehouse_service import WarehouseService
from .material_service import MaterialService


class ReportService:
    """报表服务"""
    
    @staticmethod
    def get_monthly_report(db: Session, year: int, month: int, warehouse_id: Optional[int] = None) -> MonthlyReport:
        """获取月度报表"""
        
        # 月入库汇总
        stock_in_query = db.query(
            StockInItem.material_id,
            Material.code.label("material_code"),
            Material.name.label("material_name"),
            Material.specification,
            MeasureUnit.name.label("unit_name"),
            func.sum(StockInItem.quantity).label("quantity"),
            func.sum(StockInItem.amount).label("amount")
        ).join(
            StockInRecord, StockInItem.record_id == StockInRecord.id
        ).join(
            Material, StockInItem.material_id == Material.id
        ).outerjoin(
            MeasureUnit, Material.unit_id == MeasureUnit.id
        ).filter(
            extract("year", StockInRecord.record_date) == year,
            extract("month", StockInRecord.record_date) == month
        )
        
        if warehouse_id:
            stock_in_query = stock_in_query.filter(StockInRecord.warehouse_id == warehouse_id)
        
        stock_in_query = stock_in_query.group_by(
            StockInItem.material_id, Material.code, Material.name,
            Material.specification, MeasureUnit.name
        )
        
        stock_in_items = []
        total_in_quantity = 0
        total_in_amount = Decimal("0.00")
        
        for row in stock_in_query.all():
            stock_in_items.append(MaterialSummary(
                material_id=row.material_id,
                material_code=row.material_code,
                material_name=row.material_name,
                specification=row.specification,
                unit_name=row.unit_name,
                quantity=row.quantity or 0,
                amount=row.amount or Decimal("0.00")
            ))
            total_in_quantity += row.quantity or 0
            total_in_amount += row.amount or Decimal("0.00")
        
        # 入库单数量
        in_record_query = db.query(func.count(StockInRecord.id)).filter(
            extract("year", StockInRecord.record_date) == year,
            extract("month", StockInRecord.record_date) == month
        )
        if warehouse_id:
            in_record_query = in_record_query.filter(StockInRecord.warehouse_id == warehouse_id)
        total_in_records = in_record_query.scalar() or 0
        
        stock_in_summary = MonthlyStockInSummary(
            total_records=total_in_records,
            total_quantity=total_in_quantity,
            total_amount=total_in_amount,
            items=stock_in_items
        )
        
        # 月出库汇总
        stock_out_query = db.query(
            StockOutItem.material_id,
            Material.code.label("material_code"),
            Material.name.label("material_name"),
            Material.specification,
            MeasureUnit.name.label("unit_name"),
            func.sum(StockOutItem.quantity).label("quantity"),
            func.sum(StockOutItem.amount).label("amount")
        ).join(
            StockOutRecord, StockOutItem.record_id == StockOutRecord.id
        ).join(
            Material, StockOutItem.material_id == Material.id
        ).outerjoin(
            MeasureUnit, Material.unit_id == MeasureUnit.id
        ).filter(
            extract("year", StockOutRecord.record_date) == year,
            extract("month", StockOutRecord.record_date) == month
        )
        
        if warehouse_id:
            stock_out_query = stock_out_query.filter(StockOutRecord.warehouse_id == warehouse_id)
        
        stock_out_query = stock_out_query.group_by(
            StockOutItem.material_id, Material.code, Material.name,
            Material.specification, MeasureUnit.name
        )
        
        stock_out_items = []
        total_out_quantity = 0
        total_out_amount = Decimal("0.00")
        
        for row in stock_out_query.all():
            stock_out_items.append(MaterialSummary(
                material_id=row.material_id,
                material_code=row.material_code,
                material_name=row.material_name,
                specification=row.specification,
                unit_name=row.unit_name,
                quantity=row.quantity or 0,
                amount=row.amount or Decimal("0.00")
            ))
            total_out_quantity += row.quantity or 0
            total_out_amount += row.amount or Decimal("0.00")
        
        # 出库单数量
        out_record_query = db.query(func.count(StockOutRecord.id)).filter(
            extract("year", StockOutRecord.record_date) == year,
            extract("month", StockOutRecord.record_date) == month
        )
        if warehouse_id:
            out_record_query = out_record_query.filter(StockOutRecord.warehouse_id == warehouse_id)
        total_out_records = out_record_query.scalar() or 0
        
        stock_out_summary = MonthlyStockOutSummary(
            total_records=total_out_records,
            total_quantity=total_out_quantity,
            total_amount=total_out_amount,
            items=stock_out_items
        )
        
        # 当前库存汇总
        stock_query = db.query(
            Stock.warehouse_id,
            Warehouse.name.label("warehouse_name"),
            func.count(Stock.id).label("total_items"),
            func.sum(Stock.quantity).label("total_quantity"),
            func.sum(Stock.total_amount).label("total_amount")
        ).join(
            Warehouse, Stock.warehouse_id == Warehouse.id
        ).filter(Stock.quantity > 0)
        
        if warehouse_id:
            stock_query = stock_query.filter(Stock.warehouse_id == warehouse_id)
        
        stock_query = stock_query.group_by(Stock.warehouse_id, Warehouse.name)
        
        current_stock = []
        for row in stock_query.all():
            current_stock.append(CurrentStockSummary(
                warehouse_id=row.warehouse_id,
                warehouse_name=row.warehouse_name,
                total_items=row.total_items or 0,
                total_quantity=row.total_quantity or 0,
                total_amount=row.total_amount or Decimal("0.00")
            ))
        
        # 仓库名称
        warehouse_name = None
        if warehouse_id:
            warehouse = WarehouseService.get_by_id(db, warehouse_id)
            if warehouse:
                warehouse_name = warehouse.name
        
        return MonthlyReport(
            year=year,
            month=month,
            warehouse_id=warehouse_id,
            warehouse_name=warehouse_name,
            stock_in_summary=stock_in_summary,
            stock_out_summary=stock_out_summary,
            current_stock=current_stock,
            generated_at=datetime.now()
        )
    
    @staticmethod
    def get_dashboard_stats(db: Session) -> DashboardStats:
        """获取仪表盘统计数据"""
        
        # 仓库总数
        total_warehouses = WarehouseService.get_count(db, is_active=True)
        
        # 物料总数
        total_materials = MaterialService.get_count(db, is_active=True)
        
        # 库存总价值
        total_stock_value = StockService.get_total_value(db)
        
        # 今日入库/出库
        today_stock_in = StockInService.get_today_count(db)
        today_stock_out = StockOutService.get_today_count(db)
        
        # 低库存预警数
        low_stock = StockService.get_low_stock(db)
        low_stock_count = len(low_stock)
        
        # 最近入库记录
        recent_in = db.query(StockInRecord).order_by(
            StockInRecord.id.desc()
        ).limit(5).all()
        recent_stock_in = []
        for r in recent_in:
            recent_stock_in.append({
                "id": r.id,
                "record_no": r.record_no,
                "warehouse_name": r.warehouse.name if r.warehouse else "",
                "total_quantity": r.total_quantity,
                "total_amount": float(r.total_amount),
                "record_date": r.record_date.isoformat() if r.record_date else ""
            })
        
        # 最近出库记录
        recent_out = db.query(StockOutRecord).order_by(
            StockOutRecord.id.desc()
        ).limit(5).all()
        recent_stock_out = []
        for r in recent_out:
            recent_stock_out.append({
                "id": r.id,
                "record_no": r.record_no,
                "warehouse_name": r.warehouse.name if r.warehouse else "",
                "total_quantity": r.total_quantity,
                "total_amount": float(r.total_amount),
                "record_date": r.record_date.isoformat() if r.record_date else ""
            })
        
        return DashboardStats(
            total_warehouses=total_warehouses,
            total_materials=total_materials,
            total_stock_value=total_stock_value,
            today_stock_in=today_stock_in,
            today_stock_out=today_stock_out,
            low_stock_count=low_stock_count,
            recent_stock_in=recent_stock_in,
            recent_stock_out=recent_stock_out
        )
