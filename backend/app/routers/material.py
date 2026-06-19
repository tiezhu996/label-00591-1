"""
物料管理路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..schemas.material import MaterialCreate, MaterialUpdate, MaterialResponse
from ..services.material_service import MaterialService
from ..utils.security import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/materials", tags=["物料管理"])


@router.get("", response_model=dict, summary="获取物料列表")
async def get_materials(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    code: Optional[str] = Query(None, description="物料编号"),
    name: Optional[str] = Query(None, description="物料名称"),
    specification: Optional[str] = Query(None, description="规格型号"),
    category_id: Optional[int] = Query(None, description="分类ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取物料列表"""
    skip = (page - 1) * page_size
    materials = MaterialService.get_list(
        db, skip=skip, limit=page_size, is_active=is_active,
        code=code, name=name, specification=specification, category_id=category_id
    )
    total = MaterialService.get_count(
        db, is_active=is_active, code=code, name=name,
        specification=specification, category_id=category_id
    )
    
    # 组装响应数据，包含关联信息
    result_list = []
    for m in materials:
        data = MaterialResponse.model_validate(m)
        data.category_name = m.category.name if m.category else None
        data.unit_name = m.unit.name if m.unit else None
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


@router.get("/all", response_model=dict, summary="获取所有物料")
async def get_all_materials(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取所有启用的物料(用于下拉选择)"""
    materials = MaterialService.get_list(db, skip=0, limit=10000, is_active=True)
    result_list = []
    for m in materials:
        data = MaterialResponse.model_validate(m)
        data.category_name = m.category.name if m.category else None
        data.unit_name = m.unit.name if m.unit else None
        result_list.append(data)
    return {
        "code": 200,
        "message": "获取成功",
        "data": result_list
    }


@router.get("/{material_id}", response_model=dict, summary="获取物料详情")
async def get_material(
    material_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取物料详情"""
    material = MaterialService.get_by_id(db, material_id)
    if not material:
        raise HTTPException(status_code=404, detail="物料不存在")
    
    data = MaterialResponse.model_validate(material)
    data.category_name = material.category.name if material.category else None
    data.unit_name = material.unit.name if material.unit else None
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": data
    }


@router.post("", response_model=dict, summary="创建物料")
async def create_material(
    material_data: MaterialCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建物料"""
    existing = MaterialService.get_by_code(db, material_data.code)
    if existing:
        raise HTTPException(status_code=400, detail="物料编号已存在")
    
    material = MaterialService.create(db, material_data)
    data = MaterialResponse.model_validate(material)
    data.category_name = material.category.name if material.category else None
    data.unit_name = material.unit.name if material.unit else None
    
    return {
        "code": 200,
        "message": "创建成功",
        "data": data
    }


@router.put("/{material_id}", response_model=dict, summary="更新物料")
async def update_material(
    material_id: int,
    material_data: MaterialUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新物料"""
    material = MaterialService.update(db, material_id, material_data)
    if not material:
        raise HTTPException(status_code=404, detail="物料不存在")
    
    data = MaterialResponse.model_validate(material)
    data.category_name = material.category.name if material.category else None
    data.unit_name = material.unit.name if material.unit else None
    
    return {
        "code": 200,
        "message": "更新成功",
        "data": data
    }


@router.delete("/{material_id}", response_model=dict, summary="删除物料")
async def delete_material(
    material_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除物料"""
    success = MaterialService.delete(db, material_id)
    if not success:
        raise HTTPException(status_code=404, detail="物料不存在")
    
    return {
        "code": 200,
        "message": "删除成功",
        "data": None
    }
