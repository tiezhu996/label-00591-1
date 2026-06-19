"""
物料相关模式
"""
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal


# ========== 物料分类 ==========
class CategoryBase(BaseModel):
    """分类基础模式"""
    code: str
    name: str
    parent_id: Optional[int] = None
    description: Optional[str] = None
    is_active: bool = True


class CategoryCreate(CategoryBase):
    """创建分类模式"""
    pass


class CategoryUpdate(BaseModel):
    """更新分类模式"""
    name: Optional[str] = None
    parent_id: Optional[int] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class CategoryResponse(CategoryBase):
    """分类响应模式"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ========== 计量单位 ==========
class UnitBase(BaseModel):
    """单位基础模式"""
    code: str
    name: str
    description: Optional[str] = None
    is_active: bool = True


class UnitCreate(UnitBase):
    """创建单位模式"""
    pass


class UnitUpdate(BaseModel):
    """更新单位模式"""
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class UnitResponse(UnitBase):
    """单位响应模式"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ========== 物料 ==========
class MaterialBase(BaseModel):
    """物料基础模式"""
    code: str
    name: str
    specification: Optional[str] = None
    category_id: Optional[int] = None
    unit_id: Optional[int] = None
    unit_price: Decimal = Decimal("0.00")
    min_stock: int = 0
    max_stock: int = 0
    description: Optional[str] = None
    is_active: bool = True


class MaterialCreate(MaterialBase):
    """创建物料模式"""
    pass


class MaterialUpdate(BaseModel):
    """更新物料模式"""
    name: Optional[str] = None
    specification: Optional[str] = None
    category_id: Optional[int] = None
    unit_id: Optional[int] = None
    unit_price: Optional[Decimal] = None
    min_stock: Optional[int] = None
    max_stock: Optional[int] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None


class MaterialResponse(MaterialBase):
    """物料响应模式"""
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    category_name: Optional[str] = None
    unit_name: Optional[str] = None
    
    class Config:
        from_attributes = True
