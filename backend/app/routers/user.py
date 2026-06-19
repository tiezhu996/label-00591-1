"""
用户管理路由
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..schemas.user import UserCreate, UserUpdate, UserResponse
from ..services.user_service import UserService
from ..utils.security import get_current_user, get_current_admin
from ..models.user import User

router = APIRouter(prefix="/api/users", tags=["用户管理"])


@router.get("", response_model=dict, summary="获取用户列表")
async def get_users(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """获取用户列表(需要管理员权限)"""
    skip = (page - 1) * page_size
    users = UserService.get_list(db, skip=skip, limit=page_size)
    total = UserService.get_count(db)
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "list": [UserResponse.model_validate(u) for u in users],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.get("/{user_id}", response_model=dict, summary="获取用户详情")
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户详情"""
    user = UserService.get_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": UserResponse.model_validate(user)
    }


@router.post("", response_model=dict, summary="创建用户")
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """创建用户(需要管理员权限)"""
    # 检查用户名是否已存在
    existing = UserService.get_by_username(db, user_data.username)
    if existing:
        raise HTTPException(status_code=400, detail="用户名已存在")
    
    user = UserService.create(db, user_data)
    return {
        "code": 200,
        "message": "创建成功",
        "data": UserResponse.model_validate(user)
    }


@router.put("/{user_id}", response_model=dict, summary="更新用户")
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """更新用户(需要管理员权限)"""
    user = UserService.update(db, user_id, user_data)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return {
        "code": 200,
        "message": "更新成功",
        "data": UserResponse.model_validate(user)
    }


@router.delete("/{user_id}", response_model=dict, summary="删除用户")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_admin)
):
    """删除用户(需要管理员权限)"""
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="不能删除自己")
    
    success = UserService.delete(db, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    return {
        "code": 200,
        "message": "删除成功",
        "data": None
    }
