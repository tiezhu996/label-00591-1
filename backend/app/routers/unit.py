"""
计量单位路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..schemas.material import UnitCreate, UnitUpdate, UnitResponse
from ..services.material_service import UnitService
from ..utils.security import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/units", tags=["计量单位"])


@router.get("", response_model=dict, summary="获取单位列表")
async def get_units(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取单位列表"""
    skip = (page - 1) * page_size
    units = UnitService.get_list(db, skip=skip, limit=page_size, is_active=is_active)
    total = UnitService.get_count(db, is_active=is_active)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "list": [UnitResponse.model_validate(u) for u in units],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.get("/all", response_model=dict, summary="获取所有单位")
async def get_all_units(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取所有启用的单位(用于下拉选择)"""
    units = UnitService.get_list(db, skip=0, limit=1000, is_active=True)
    return {
        "code": 200,
        "message": "获取成功",
        "data": [UnitResponse.model_validate(u) for u in units]
    }


@router.get("/{unit_id}", response_model=dict, summary="获取单位详情")
async def get_unit(
    unit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取单位详情"""
    unit = UnitService.get_by_id(db, unit_id)
    if not unit:
        raise HTTPException(status_code=404, detail="单位不存在")
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": UnitResponse.model_validate(unit)
    }


@router.post("", response_model=dict, summary="创建单位")
async def create_unit(
    unit_data: UnitCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建单位"""
    existing = UnitService.get_by_code(db, unit_data.code)
    if existing:
        raise HTTPException(status_code=400, detail="单位编号已存在")
    
    unit = UnitService.create(db, unit_data)
    return {
        "code": 200,
        "message": "创建成功",
        "data": UnitResponse.model_validate(unit)
    }


@router.put("/{unit_id}", response_model=dict, summary="更新单位")
async def update_unit(
    unit_id: int,
    unit_data: UnitUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新单位"""
    unit = UnitService.update(db, unit_id, unit_data)
    if not unit:
        raise HTTPException(status_code=404, detail="单位不存在")
    
    return {
        "code": 200,
        "message": "更新成功",
        "data": UnitResponse.model_validate(unit)
    }


@router.delete("/{unit_id}", response_model=dict, summary="删除单位")
async def delete_unit(
    unit_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除单位"""
    success = UnitService.delete(db, unit_id)
    if not success:
        raise HTTPException(status_code=404, detail="单位不存在")
    
    return {
        "code": 200,
        "message": "删除成功",
        "data": None
    }
