"""
库存相关模式
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from decimal import Decimal


# ========== 库存 ==========
class StockBase(BaseModel):
    """库存基础模式"""
    warehouse_id: int
    material_id: int
    quantity: int = 0
    total_amount: Decimal = Decimal("0.00")


class StockResponse(StockBase):
    """库存响应模式"""
    id: int
    updated_at: Optional[datetime] = None
    warehouse_name: Optional[str] = None
    material_code: Optional[str] = None
    material_name: Optional[str] = None
    material_spec: Optional[str] = None
    unit_name: Optional[str] = None
    unit_price: Optional[Decimal] = None
    
    class Config:
        from_attributes = True


class StockQuery(BaseModel):
    """库存查询模式"""
    warehouse_id: Optional[int] = None
    material_code: Optional[str] = None
    material_name: Optional[str] = None
    specification: Optional[str] = None
    category_id: Optional[int] = None


# ========== 入库明细 ==========
class StockInItemBase(BaseModel):
    """入库明细基础模式"""
    material_id: int
    quantity: int
    unit_price: Decimal
    remark: Optional[str] = None


class StockInItemCreate(StockInItemBase):
    """创建入库明细"""
    pass


class StockInItemResponse(StockInItemBase):
    """入库明细响应"""
    id: int
    record_id: int
    amount: Decimal
    material_code: Optional[str] = None
    material_name: Optional[str] = None
    material_spec: Optional[str] = None
    unit_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# ========== 入库单 ==========
class StockInRecordBase(BaseModel):
    """入库单基础模式"""
    warehouse_id: int
    supplier: Optional[str] = None
    operator: Optional[str] = None
    remark: Optional[str] = None
    record_date: Optional[datetime] = None


class StockInRecordCreate(StockInRecordBase):
    """创建入库单"""
    items: List[StockInItemCreate]


class StockInRecordResponse(StockInRecordBase):
    """入库单响应"""
    id: int
    record_no: str
    total_quantity: int
    total_amount: Decimal
    created_at: datetime
    warehouse_name: Optional[str] = None
    items: Optional[List[StockInItemResponse]] = None
    
    class Config:
        from_attributes = True


class StockInQuery(BaseModel):
    """入库查询模式"""
    warehouse_id: Optional[int] = None
    material_code: Optional[str] = None
    material_name: Optional[str] = None
    specification: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None


# ========== 出库明细 ==========
class StockOutItemBase(BaseModel):
    """出库明细基础模式"""
    material_id: int
    quantity: int
    unit_price: Decimal
    remark: Optional[str] = None


class StockOutItemCreate(StockOutItemBase):
    """创建出库明细"""
    pass


class StockOutItemResponse(StockOutItemBase):
    """出库明细响应"""
    id: int
    record_id: int
    amount: Decimal
    material_code: Optional[str] = None
    material_name: Optional[str] = None
    material_spec: Optional[str] = None
    unit_name: Optional[str] = None
    
    class Config:
        from_attributes = True


# ========== 出库单 ==========
class StockOutRecordBase(BaseModel):
    """出库单基础模式"""
    warehouse_id: int
    receiver: Optional[str] = None
    operator: Optional[str] = None
    remark: Optional[str] = None
    record_date: Optional[datetime] = None


class StockOutRecordCreate(StockOutRecordBase):
    """创建出库单"""
    items: List[StockOutItemCreate]


class StockOutRecordResponse(StockOutRecordBase):
    """出库单响应"""
    id: int
    record_no: str
    total_quantity: int
    total_amount: Decimal
    created_at: datetime
    warehouse_name: Optional[str] = None
    items: Optional[List[StockOutItemResponse]] = None
    
    class Config:
        from_attributes = True


class StockOutQuery(BaseModel):
    """出库查询模式"""
    warehouse_id: Optional[int] = None
    material_code: Optional[str] = None
    material_name: Optional[str] = None
    specification: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
