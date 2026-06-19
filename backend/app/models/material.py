"""
物料相关模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base


class MaterialCategory(Base):
    """物料分类表"""
    __tablename__ = "material_categories"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, index=True, nullable=False, comment="分类编号")
    name = Column(String(100), nullable=False, comment="分类名称")
    parent_id = Column(Integer, ForeignKey("material_categories.id"), nullable=True, comment="父分类ID")
    description = Column(Text, nullable=True, comment="备注说明")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")


class MeasureUnit(Base):
    """计量单位表"""
    __tablename__ = "measure_units"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(20), unique=True, index=True, nullable=False, comment="单位编号")
    name = Column(String(50), nullable=False, comment="单位名称")
    description = Column(Text, nullable=True, comment="备注说明")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")


class Material(Base):
    """物料表"""
    __tablename__ = "materials"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, index=True, nullable=False, comment="物料编号")
    name = Column(String(100), nullable=False, comment="物料名称")
    specification = Column(String(200), nullable=True, comment="规格型号")
    category_id = Column(Integer, ForeignKey("material_categories.id"), nullable=True, comment="分类ID")
    unit_id = Column(Integer, ForeignKey("measure_units.id"), nullable=True, comment="计量单位ID")
    unit_price = Column(Numeric(12, 2), default=0, comment="单价")
    min_stock = Column(Integer, default=0, comment="最低库存预警")
    max_stock = Column(Integer, default=0, comment="最高库存预警")
    description = Column(Text, nullable=True, comment="备注说明")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
    
    # 关联关系
    category = relationship("MaterialCategory", backref="materials")
    unit = relationship("MeasureUnit", backref="materials")
