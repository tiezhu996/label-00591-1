"""
库存相关模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class Stock(Base):
    """库存表"""
    __tablename__ = "stocks"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False, comment="仓库ID")
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False, comment="物料ID")
    quantity = Column(Integer, default=0, comment="库存数量")
    total_amount = Column(Numeric(14, 2), default=0, comment="库存金额")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    warehouse = relationship("Warehouse", backref="stocks")
    material = relationship("Material", backref="stocks")


class StockInRecord(Base):
    """入库单表"""
    __tablename__ = "stock_in_records"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    record_no = Column(String(50), unique=True, index=True, nullable=False, comment="入库单号")
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False, comment="仓库ID")
    supplier = Column(String(100), nullable=True, comment="供应商")
    operator = Column(String(50), nullable=True, comment="经办人")
    total_quantity = Column(Integer, default=0, comment="总数量")
    total_amount = Column(Numeric(14, 2), default=0, comment="总金额")
    remark = Column(Text, nullable=True, comment="备注")
    record_date = Column(DateTime, server_default=func.now(), comment="入库日期")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    
    # 关联关系
    warehouse = relationship("Warehouse", backref="stock_in_records")
    items = relationship("StockInItem", back_populates="record", cascade="all, delete-orphan")


class StockInItem(Base):
    """入库明细表"""
    __tablename__ = "stock_in_items"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    record_id = Column(Integer, ForeignKey("stock_in_records.id"), nullable=False, comment="入库单ID")
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False, comment="物料ID")
    quantity = Column(Integer, default=0, comment="数量")
    unit_price = Column(Numeric(12, 2), default=0, comment="单价")
    amount = Column(Numeric(14, 2), default=0, comment="金额")
    remark = Column(Text, nullable=True, comment="备注")
    
    # 关联关系
    record = relationship("StockInRecord", back_populates="items")
    material = relationship("Material", backref="stock_in_items")


class StockOutRecord(Base):
    """出库单表"""
    __tablename__ = "stock_out_records"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    record_no = Column(String(50), unique=True, index=True, nullable=False, comment="出库单号")
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False, comment="仓库ID")
    receiver = Column(String(100), nullable=True, comment="领用人/单位")
    operator = Column(String(50), nullable=True, comment="经办人")
    total_quantity = Column(Integer, default=0, comment="总数量")
    total_amount = Column(Numeric(14, 2), default=0, comment="总金额")
    remark = Column(Text, nullable=True, comment="备注")
    record_date = Column(DateTime, server_default=func.now(), comment="出库日期")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    
    # 关联关系
    warehouse = relationship("Warehouse", backref="stock_out_records")
    items = relationship("StockOutItem", back_populates="record", cascade="all, delete-orphan")


class StockOutItem(Base):
    """出库明细表"""
    __tablename__ = "stock_out_items"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    record_id = Column(Integer, ForeignKey("stock_out_records.id"), nullable=False, comment="出库单ID")
    material_id = Column(Integer, ForeignKey("materials.id"), nullable=False, comment="物料ID")
    quantity = Column(Integer, default=0, comment="数量")
    unit_price = Column(Numeric(12, 2), default=0, comment="单价")
    amount = Column(Numeric(14, 2), default=0, comment="金额")
    remark = Column(Text, nullable=True, comment="备注")
    
    # 关联关系
    record = relationship("StockOutRecord", back_populates="items")
    material = relationship("Material", backref="stock_out_items")
