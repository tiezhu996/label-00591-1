"""
仓库服务
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from ..models.warehouse import Warehouse
from ..schemas.warehouse import WarehouseCreate, WarehouseUpdate


class WarehouseService:
    """仓库服务类"""
    
    @staticmethod
    def get_by_id(db: Session, warehouse_id: int) -> Optional[Warehouse]:
        """根据ID获取仓库"""
        return db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
    
    @staticmethod
    def get_by_code(db: Session, code: str) -> Optional[Warehouse]:
        """根据编号获取仓库"""
        return db.query(Warehouse).filter(Warehouse.code == code).first()
    
    @staticmethod
    def get_list(db: Session, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[Warehouse]:
        """获取仓库列表"""
        query = db.query(Warehouse)
        if is_active is not None:
            query = query.filter(Warehouse.is_active == is_active)
        return query.order_by(Warehouse.id.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(db: Session, is_active: Optional[bool] = None) -> int:
        """获取仓库总数"""
        query = db.query(Warehouse)
        if is_active is not None:
            query = query.filter(Warehouse.is_active == is_active)
        return query.count()
    
    @staticmethod
    def create(db: Session, warehouse_data: WarehouseCreate) -> Warehouse:
        """创建仓库"""
        db_warehouse = Warehouse(**warehouse_data.model_dump())
        db.add(db_warehouse)
        db.commit()
        db.refresh(db_warehouse)
        return db_warehouse
    
    @staticmethod
    def update(db: Session, warehouse_id: int, warehouse_data: WarehouseUpdate) -> Optional[Warehouse]:
        """更新仓库"""
        db_warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
        if not db_warehouse:
            return None
        
        update_data = warehouse_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_warehouse, key, value)
        
        db.commit()
        db.refresh(db_warehouse)
        return db_warehouse
    
    @staticmethod
    def delete(db: Session, warehouse_id: int) -> bool:
        """删除仓库"""
        db_warehouse = db.query(Warehouse).filter(Warehouse.id == warehouse_id).first()
        if not db_warehouse:
            return False
        db.delete(db_warehouse)
        db.commit()
        return True
