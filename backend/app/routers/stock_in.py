"""
入库管理路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from ..database import get_db
from ..schemas.stock import StockInRecordCreate, StockInRecordResponse, StockInItemResponse
from ..services.stock_service import StockInService
from ..utils.security import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/stock-in", tags=["入库管理"])


@router.get("", response_model=dict, summary="获取入库单列表")
async def get_stock_in_records(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    warehouse_id: Optional[int] = Query(None, description="仓库ID"),
    material_code: Optional[str] = Query(None, description="物料编号"),
    material_name: Optional[str] = Query(None, description="物料名称"),
    specification: Optional[str] = Query(None, description="规格型号"),
    start_date: Optional[str] = Query(None, description="开始日期"),
    end_date: Optional[str] = Query(None, description="结束日期"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取入库单列表"""
    skip = (page - 1) * page_size
    
    # 解析日期
    start_dt = None
    end_dt = None
    if start_date:
        try:
            start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        except:
            pass
    if end_date:
        try:
            end_dt = datetime.strptime(end_date, "%Y-%m-%d")
            end_dt = end_dt.replace(hour=23, minute=59, second=59)
        except:
            pass
    
    records = StockInService.get_list(
        db, skip=skip, limit=page_size,
        warehouse_id=warehouse_id, material_code=material_code,
        material_name=material_name, specification=specification,
        start_date=start_dt, end_date=end_dt
    )
    total = StockInService.get_count(
        db, warehouse_id=warehouse_id, material_code=material_code,
        material_name=material_name, specification=specification,
        start_date=start_dt, end_date=end_dt
    )
    
    # 组装响应数据
    result_list = []
    for r in records:
        data = StockInRecordResponse(
            id=r.id,
            record_no=r.record_no,
            warehouse_id=r.warehouse_id,
            supplier=r.supplier,
            operator=r.operator,
            total_quantity=r.total_quantity,
            total_amount=r.total_amount,
            remark=r.remark,
            record_date=r.record_date,
            created_at=r.created_at,
            warehouse_name=r.warehouse.name if r.warehouse else None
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


@router.get("/{record_id}", response_model=dict, summary="获取入库单详情")
async def get_stock_in_record(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取入库单详情"""
    record = StockInService.get_by_id(db, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="入库单不存在")
    
    # 组装明细数据
    items = []
    for item in record.items:
        item_data = StockInItemResponse(
            id=item.id,
            record_id=item.record_id,
            material_id=item.material_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            amount=item.amount,
            remark=item.remark,
            material_code=item.material.code if item.material else None,
            material_name=item.material.name if item.material else None,
            material_spec=item.material.specification if item.material else None,
            unit_name=item.material.unit.name if item.material and item.material.unit else None
        )
        items.append(item_data)
    
    data = StockInRecordResponse(
        id=record.id,
        record_no=record.record_no,
        warehouse_id=record.warehouse_id,
        supplier=record.supplier,
        operator=record.operator,
        total_quantity=record.total_quantity,
        total_amount=record.total_amount,
        remark=record.remark,
        record_date=record.record_date,
        created_at=record.created_at,
        warehouse_name=record.warehouse.name if record.warehouse else None,
        items=items
    )
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": data
    }


@router.post("", response_model=dict, summary="创建入库单")
async def create_stock_in_record(
    record_data: StockInRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建入库单"""
    if not record_data.items or len(record_data.items) == 0:
        raise HTTPException(status_code=400, detail="入库明细不能为空")
    
    record = StockInService.create(db, record_data)
    
    # 组装明细数据
    items = []
    for item in record.items:
        item_data = StockInItemResponse(
            id=item.id,
            record_id=item.record_id,
            material_id=item.material_id,
            quantity=item.quantity,
            unit_price=item.unit_price,
            amount=item.amount,
            remark=item.remark,
            material_code=item.material.code if item.material else None,
            material_name=item.material.name if item.material else None,
            material_spec=item.material.specification if item.material else None,
            unit_name=item.material.unit.name if item.material and item.material.unit else None
        )
        items.append(item_data)
    
    data = StockInRecordResponse(
        id=record.id,
        record_no=record.record_no,
        warehouse_id=record.warehouse_id,
        supplier=record.supplier,
        operator=record.operator,
        total_quantity=record.total_quantity,
        total_amount=record.total_amount,
        remark=record.remark,
        record_date=record.record_date,
        created_at=record.created_at,
        warehouse_name=record.warehouse.name if record.warehouse else None,
        items=items
    )
    
    return {
        "code": 200,
        "message": "入库成功",
        "data": data
    }
