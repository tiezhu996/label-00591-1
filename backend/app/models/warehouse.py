"""
仓库模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.sql import func
from ..database import Base


class Warehouse(Base):
    """仓库表"""
    __tablename__ = "warehouses"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    code = Column(String(50), unique=True, index=True, nullable=False, comment="仓库编号")
    name = Column(String(100), nullable=False, comment="仓库名称")
    location = Column(String(255), nullable=True, comment="仓库位置")
    manager = Column(String(50), nullable=True, comment="负责人")
    phone = Column(String(20), nullable=True, comment="联系电话")
    description = Column(Text, nullable=True, comment="备注说明")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), comment="更新时间")
