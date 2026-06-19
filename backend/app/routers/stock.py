"""
库存管理路由
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..schemas.stock import StockResponse
from ..services.stock_service import StockService
from ..utils.security import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/stocks", tags=["库存管理"])


@router.get("", response_model=dict, summary="获取库存列表")
async def get_stocks(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    warehouse_id: Optional[int] = Query(None, description="仓库ID"),
    material_code: Optional[str] = Query(None, description="物料编号"),
    material_name: Optional[str] = Query(None, description="物料名称"),
    specification: Optional[str] = Query(None, description="规格型号"),
    category_id: Optional[int] = Query(None, description="分类ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取库存列表"""
    skip = (page - 1) * page_size
    stocks = StockService.get_list(
        db, skip=skip, limit=page_size,
        warehouse_id=warehouse_id, material_code=material_code,
        material_name=material_name, specification=specification,
        category_id=category_id
    )
    total = StockService.get_count(
        db, warehouse_id=warehouse_id, material_code=material_code,
        material_name=material_name, specification=specification,
        category_id=category_id
    )
    
    # 组装响应数据
    result_list = []
    for s in stocks:
        data = StockResponse(
            id=s.id,
            warehouse_id=s.warehouse_id,
            material_id=s.material_id,
            quantity=s.quantity,
            total_amount=s.total_amount,
            updated_at=s.updated_at,
            warehouse_name=s.warehouse.name if s.warehouse else None,
            material_code=s.material.code if s.material else None,
            material_name=s.material.name if s.material else None,
            material_spec=s.material.specification if s.material else None,
            unit_name=s.material.unit.name if s.material and s.material.unit else None,
            unit_price=s.material.unit_price if s.material else None
        )
        result_list.append(data)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "list": result_list,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.get("/low-stock", response_model=dict, summary="获取低库存预警")
async def get_low_stock(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取低库存预警列表"""
    stocks = StockService.get_low_stock(db)
    
    result_list = []
    for s in stocks:
        data = StockResponse(
            id=s.id,
            warehouse_id=s.warehouse_id,
            material_id=s.material_id,
            quantity=s.quantity,
            total_amount=s.total_amount,
            updated_at=s.updated_at,
            warehouse_name=s.warehouse.name if s.warehouse else None,
            material_code=s.material.code if s.material else None,
            material_name=s.material.name if s.material else None,
            material_spec=s.material.specification if s.material else None,
            unit_name=s.material.unit.name if s.material and s.material.unit else None,
            unit_price=s.material.unit_price if s.material else None
        )
        result_list.append(data)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": result_list
    }


@router.get("/total-value", response_model=dict, summary="获取库存总价值")
async def get_total_value(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取库存总价值"""
    total_value = StockService.get_total_value(db)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "total_value": float(total_value)
        }
    }
