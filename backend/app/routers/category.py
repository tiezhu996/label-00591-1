"""
物料分类路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from ..database import get_db
from ..schemas.material import CategoryCreate, CategoryUpdate, CategoryResponse
from ..services.material_service import CategoryService
from ..utils.security import get_current_user
from ..models.user import User

router = APIRouter(prefix="/api/categories", tags=["物料分类"])


@router.get("", response_model=dict, summary="获取分类列表")
async def get_categories(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取分类列表"""
    skip = (page - 1) * page_size
    categories = CategoryService.get_list(db, skip=skip, limit=page_size, is_active=is_active)
    total = CategoryService.get_count(db, is_active=is_active)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "list": [CategoryResponse.model_validate(c) for c in categories],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.get("/all", response_model=dict, summary="获取所有分类")
async def get_all_categories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取所有启用的分类(用于下拉选择)"""
    categories = CategoryService.get_list(db, skip=0, limit=1000, is_active=True)
    return {
        "code": 200,
        "message": "获取成功",
        "data": [CategoryResponse.model_validate(c) for c in categories]
    }


@router.get("/{category_id}", response_model=dict, summary="获取分类详情")
async def get_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取分类详情"""
    category = CategoryService.get_by_id(db, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": CategoryResponse.model_validate(category)
    }


@router.post("", response_model=dict, summary="创建分类")
async def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建分类"""
    existing = CategoryService.get_by_code(db, category_data.code)
    if existing:
        raise HTTPException(status_code=400, detail="分类编号已存在")
    
    category = CategoryService.create(db, category_data)
    return {
        "code": 200,
        "message": "创建成功",
        "data": CategoryResponse.model_validate(category)
    }


@router.put("/{category_id}", response_model=dict, summary="更新分类")
async def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新分类"""
    category = CategoryService.update(db, category_id, category_data)
    if not category:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    return {
        "code": 200,
        "message": "更新成功",
        "data": CategoryResponse.model_validate(category)
    }


@router.delete("/{category_id}", response_model=dict, summary="删除分类")
async def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除分类"""
    success = CategoryService.delete(db, category_id)
    if not success:
        raise HTTPException(status_code=404, detail="分类不存在")
    
    return {
        "code": 200,
        "message": "删除成功",
        "data": None
    }
