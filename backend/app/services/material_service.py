"""
物料相关服务
"""
from sqlalchemy.orm import Session
from typing import Optional, List
from ..models.material import Material, MaterialCategory, MeasureUnit
from ..schemas.material import (
    MaterialCreate, MaterialUpdate,
    CategoryCreate, CategoryUpdate,
    UnitCreate, UnitUpdate
)


class CategoryService:
    """物料分类服务"""
    
    @staticmethod
    def get_by_id(db: Session, category_id: int) -> Optional[MaterialCategory]:
        return db.query(MaterialCategory).filter(MaterialCategory.id == category_id).first()
    
    @staticmethod
    def get_by_code(db: Session, code: str) -> Optional[MaterialCategory]:
        return db.query(MaterialCategory).filter(MaterialCategory.code == code).first()
    
    @staticmethod
    def get_list(db: Session, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[MaterialCategory]:
        query = db.query(MaterialCategory)
        if is_active is not None:
            query = query.filter(MaterialCategory.is_active == is_active)
        return query.order_by(MaterialCategory.id.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(db: Session, is_active: Optional[bool] = None) -> int:
        query = db.query(MaterialCategory)
        if is_active is not None:
            query = query.filter(MaterialCategory.is_active == is_active)
        return query.count()
    
    @staticmethod
    def create(db: Session, data: CategoryCreate) -> MaterialCategory:
        db_obj = MaterialCategory(**data.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    @staticmethod
    def update(db: Session, category_id: int, data: CategoryUpdate) -> Optional[MaterialCategory]:
        db_obj = db.query(MaterialCategory).filter(MaterialCategory.id == category_id).first()
        if not db_obj:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_obj, key, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    @staticmethod
    def delete(db: Session, category_id: int) -> bool:
        db_obj = db.query(MaterialCategory).filter(MaterialCategory.id == category_id).first()
        if not db_obj:
            return False
        db.delete(db_obj)
        db.commit()
        return True


class UnitService:
    """计量单位服务"""
    
    @staticmethod
    def get_by_id(db: Session, unit_id: int) -> Optional[MeasureUnit]:
        return db.query(MeasureUnit).filter(MeasureUnit.id == unit_id).first()
    
    @staticmethod
    def get_by_code(db: Session, code: str) -> Optional[MeasureUnit]:
        return db.query(MeasureUnit).filter(MeasureUnit.code == code).first()
    
    @staticmethod
    def get_list(db: Session, skip: int = 0, limit: int = 100, is_active: Optional[bool] = None) -> List[MeasureUnit]:
        query = db.query(MeasureUnit)
        if is_active is not None:
            query = query.filter(MeasureUnit.is_active == is_active)
        return query.order_by(MeasureUnit.id.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(db: Session, is_active: Optional[bool] = None) -> int:
        query = db.query(MeasureUnit)
        if is_active is not None:
            query = query.filter(MeasureUnit.is_active == is_active)
        return query.count()
    
    @staticmethod
    def create(db: Session, data: UnitCreate) -> MeasureUnit:
        db_obj = MeasureUnit(**data.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    @staticmethod
    def update(db: Session, unit_id: int, data: UnitUpdate) -> Optional[MeasureUnit]:
        db_obj = db.query(MeasureUnit).filter(MeasureUnit.id == unit_id).first()
        if not db_obj:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_obj, key, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    @staticmethod
    def delete(db: Session, unit_id: int) -> bool:
        db_obj = db.query(MeasureUnit).filter(MeasureUnit.id == unit_id).first()
        if not db_obj:
            return False
        db.delete(db_obj)
        db.commit()
        return True


class MaterialService:
    """物料服务"""
    
    @staticmethod
    def get_by_id(db: Session, material_id: int) -> Optional[Material]:
        return db.query(Material).filter(Material.id == material_id).first()
    
    @staticmethod
    def get_by_code(db: Session, code: str) -> Optional[Material]:
        return db.query(Material).filter(Material.code == code).first()
    
    @staticmethod
    def get_list(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        is_active: Optional[bool] = None,
        code: Optional[str] = None,
        name: Optional[str] = None,
        specification: Optional[str] = None,
        category_id: Optional[int] = None
    ) -> List[Material]:
        query = db.query(Material)
        if is_active is not None:
            query = query.filter(Material.is_active == is_active)
        if code:
            query = query.filter(Material.code.like(f"%{code}%"))
        if name:
            query = query.filter(Material.name.like(f"%{name}%"))
        if specification:
            query = query.filter(Material.specification.like(f"%{specification}%"))
        if category_id:
            query = query.filter(Material.category_id == category_id)
        return query.order_by(Material.id.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(
        db: Session,
        is_active: Optional[bool] = None,
        code: Optional[str] = None,
        name: Optional[str] = None,
        specification: Optional[str] = None,
        category_id: Optional[int] = None
    ) -> int:
        query = db.query(Material)
        if is_active is not None:
            query = query.filter(Material.is_active == is_active)
        if code:
            query = query.filter(Material.code.like(f"%{code}%"))
        if name:
            query = query.filter(Material.name.like(f"%{name}%"))
        if specification:
            query = query.filter(Material.specification.like(f"%{specification}%"))
        if category_id:
            query = query.filter(Material.category_id == category_id)
        return query.count()
    
    @staticmethod
    def create(db: Session, data: MaterialCreate) -> Material:
        db_obj = Material(**data.model_dump())
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    @staticmethod
    def update(db: Session, material_id: int, data: MaterialUpdate) -> Optional[Material]:
        db_obj = db.query(Material).filter(Material.id == material_id).first()
        if not db_obj:
            return None
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_obj, key, value)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    
    @staticmethod
    def delete(db: Session, material_id: int) -> bool:
        db_obj = db.query(Material).filter(Material.id == material_id).first()
        if not db_obj:
            return False
        db.delete(db_obj)
        db.commit()
        return True
