"""
仓库管理路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..schemas.warehouse import WarehouseCreate, WarehouseUpdate, WarehouseResponse
from ..services.warehouse_service import WarehouseService
from ..utils.security import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/warehouses", tags=["仓库管理"])


@router.get("", response_model=dict, summary="获取仓库列表")
async def get_warehouses(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取仓库列表"""
    skip = (page - 1) * page_size
    warehouses = WarehouseService.get_list(db, skip=skip, limit=page_size, is_active=is_active)
    total = WarehouseService.get_count(db, is_active=is_active)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "list": [WarehouseResponse.model_validate(w) for w in warehouses],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.get("/all", response_model=dict, summary="获取所有仓库")
async def get_all_warehouses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取所有启用的仓库(用于下拉选择)"""
    warehouses = WarehouseService.get_list(db, skip=0, limit=1000, is_active=True)
    return {
        "code": 200,
        "message": "获取成功",
        "data": [WarehouseResponse.model_validate(w) for w in warehouses]
    }


@router.get("/{warehouse_id}", response_model=dict, summary="获取仓库详情")
async def get_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取仓库详情"""
    warehouse = WarehouseService.get_by_id(db, warehouse_id)
    if not warehouse:
        raise HTTPException(status_code=404, detail="仓库不存在")
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": WarehouseResponse.model_validate(warehouse)
    }


@router.post("", response_model=dict, summary="创建仓库")
async def create_warehouse(
    warehouse_data: WarehouseCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建仓库"""
    # 检查编号是否已存在
    existing = WarehouseService.get_by_code(db, warehouse_data.code)
    if existing:
        raise HTTPException(status_code=400, detail="仓库编号已存在")
    
    warehouse = WarehouseService.create(db, warehouse_data)
    return {
        "code": 200,
        "message": "创建成功",
        "data": WarehouseResponse.model_validate(warehouse)
    }


@router.put("/{warehouse_id}", response_model=dict, summary="更新仓库")
async def update_warehouse(
    warehouse_id: int,
    warehouse_data: WarehouseUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新仓库"""
    warehouse = WarehouseService.update(db, warehouse_id, warehouse_data)
    if not warehouse:
        raise HTTPException(status_code=404, detail="仓库不存在")
    
    return {
        "code": 200,
        "message": "更新成功",
        "data": WarehouseResponse.model_validate(warehouse)
    }


@router.delete("/{warehouse_id}", response_model=dict, summary="删除仓库")
async def delete_warehouse(
    warehouse_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除仓库"""
    success = WarehouseService.delete(db, warehouse_id)
    if not success:
        raise HTTPException(status_code=404, detail="仓库不存在")
    
    return {
        "code": 200,
        "message": "删除成功",
        "data": None
    }
