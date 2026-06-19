"""
库存相关服务
"""
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from ..models.stock import Stock, StockInRecord, StockInItem, StockOutRecord, StockOutItem
from ..models.material import Material
from ..models.warehouse import Warehouse
from ..schemas.stock import (
    StockInRecordCreate, StockOutRecordCreate,
    StockQuery, StockInQuery, StockOutQuery
)
from ..utils.exceptions import BusinessException


class StockService:
    """库存服务"""
    
    @staticmethod
    def get_or_create(db: Session, warehouse_id: int, material_id: int) -> Stock:
        """获取或创建库存记录"""
        stock = db.query(Stock).filter(
            and_(Stock.warehouse_id == warehouse_id, Stock.material_id == material_id)
        ).first()
        if not stock:
            stock = Stock(
                warehouse_id=warehouse_id,
                material_id=material_id,
                quantity=0,
                total_amount=Decimal("0.00")
            )
            db.add(stock)
            db.commit()
            db.refresh(stock)
        return stock
    
    @staticmethod
    def increase(db: Session, warehouse_id: int, material_id: int, quantity: int, amount: Decimal):
        """增加库存"""
        stock = StockService.get_or_create(db, warehouse_id, material_id)
        stock.quantity += quantity
        stock.total_amount += amount
        db.commit()
        db.refresh(stock)
        return stock
    
    @staticmethod
    def decrease(db: Session, warehouse_id: int, material_id: int, quantity: int, amount: Decimal):
        """减少库存"""
        stock = StockService.get_or_create(db, warehouse_id, material_id)
        if stock.quantity <= quantity:
            raise BusinessException(400, "库存不足")
        stock.quantity -= quantity
        stock.total_amount -= amount
        if stock.total_amount < 0:
            stock.total_amount = Decimal("0.00")
        db.commit()
        db.refresh(stock)
        return stock
    
    @staticmethod
    def get_list(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        warehouse_id: Optional[int] = None,
        material_code: Optional[str] = None,
        material_name: Optional[str] = None,
        specification: Optional[str] = None,
        category_id: Optional[int] = None
    ) -> List[Stock]:
        """获取库存列表"""
        query = db.query(Stock).join(Material).join(Warehouse)
        
        if warehouse_id:
            query = query.filter(Stock.warehouse_id == warehouse_id)
        if material_code:
            query = query.filter(Material.code.like(f"%{material_code}%"))
        if material_name:
            query = query.filter(Material.name.like(f"%{material_name}%"))
        if specification:
            query = query.filter(Material.specification.like(f"%{specification}%"))
        if category_id:
            query = query.filter(Material.category_id == category_id)
        
        return query.order_by(Stock.id.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(
        db: Session,
        warehouse_id: Optional[int] = None,
        material_code: Optional[str] = None,
        material_name: Optional[str] = None,
        specification: Optional[str] = None,
        category_id: Optional[int] = None
    ) -> int:
        """获取库存总数"""
        query = db.query(Stock).join(Material)
        
        if warehouse_id:
            query = query.filter(Stock.warehouse_id == warehouse_id)
        if material_code:
            query = query.filter(Material.code.like(f"%{material_code}%"))
        if material_name:
            query = query.filter(Material.name.like(f"%{material_name}%"))
        if specification:
            query = query.filter(Material.specification.like(f"%{specification}%"))
        if category_id:
            query = query.filter(Material.category_id == category_id)
        
        return query.count()
    
    @staticmethod
    def get_low_stock(db: Session) -> List[Stock]:
        """获取低库存预警"""
        return db.query(Stock).join(Material).filter(
            and_(Stock.quantity > 0, Stock.quantity <= Material.min_stock, Material.min_stock > 0)
        ).all()
    
    @staticmethod
    def get_total_value(db: Session) -> Decimal:
        """获取库存总价值"""
        result = db.query(func.sum(Stock.total_amount)).scalar()
        return result or Decimal("0.00")


class StockInService:
    """入库服务"""
    
    @staticmethod
    def generate_record_no(db: Session) -> str:
        """生成入库单号"""
        today = datetime.now().strftime("%Y%m%d")
        prefix = f"RK{today}"
        count = db.query(StockInRecord).filter(
            StockInRecord.record_no.like(f"{prefix}%")
        ).count()
        return f"{prefix}{str(count + 1).zfill(4)}"
    
    @staticmethod
    def create(db: Session, data: StockInRecordCreate) -> StockInRecord:
        """创建入库单"""
        # 生成单号
        record_no = StockInService.generate_record_no(db)
        
        # 计算总数量和总金额
        total_quantity = 0
        total_amount = Decimal("0.00")
        
        # 创建入库单
        record = StockInRecord(
            record_no=record_no,
            warehouse_id=data.warehouse_id,
            supplier=data.supplier,
            operator=data.operator,
            remark=data.remark,
            record_date=data.record_date or datetime.now(),
            total_quantity=0,
            total_amount=Decimal("0.00")
        )
        db.add(record)
        db.flush()
        
        # 创建明细并更新库存
        for item_data in data.items:
            amount = Decimal(str(item_data.quantity)) * item_data.unit_price
            item = StockInItem(
                record_id=record.id,
                material_id=item_data.material_id,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                amount=amount,
                remark=item_data.remark
            )
            db.add(item)
            
            # 更新库存
            StockService.increase(db, data.warehouse_id, item_data.material_id, item_data.quantity, amount)
            
            total_quantity += item_data.quantity
            total_amount += amount
        
        # 更新入库单汇总
        record.total_quantity = total_quantity
        record.total_amount = total_amount
        
        db.commit()
        db.refresh(record)
        return record
    
    @staticmethod
    def get_by_id(db: Session, record_id: int) -> Optional[StockInRecord]:
        """获取入库单"""
        return db.query(StockInRecord).filter(StockInRecord.id == record_id).first()
    
    @staticmethod
    def get_list(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        warehouse_id: Optional[int] = None,
        material_code: Optional[str] = None,
        material_name: Optional[str] = None,
        specification: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[StockInRecord]:
        """获取入库单列表"""
        query = db.query(StockInRecord)
        
        if warehouse_id:
            query = query.filter(StockInRecord.warehouse_id == warehouse_id)
        if start_date:
            query = query.filter(StockInRecord.record_date >= start_date)
        if end_date:
            query = query.filter(StockInRecord.record_date <= end_date)
        
        # 如果有物料条件，需要关联查询
        if material_code or material_name or specification:
            query = query.join(StockInItem).join(Material)
            if material_code:
                query = query.filter(Material.code.like(f"%{material_code}%"))
            if material_name:
                query = query.filter(Material.name.like(f"%{material_name}%"))
            if specification:
                query = query.filter(Material.specification.like(f"%{specification}%"))
            query = query.distinct()
        
        return query.order_by(StockInRecord.id.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(
        db: Session,
        warehouse_id: Optional[int] = None,
        material_code: Optional[str] = None,
        material_name: Optional[str] = None,
        specification: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> int:
        """获取入库单总数"""
        query = db.query(StockInRecord)
        
        if warehouse_id:
            query = query.filter(StockInRecord.warehouse_id == warehouse_id)
        if start_date:
            query = query.filter(StockInRecord.record_date >= start_date)
        if end_date:
            query = query.filter(StockInRecord.record_date <= end_date)
        
        if material_code or material_name or specification:
            query = query.join(StockInItem).join(Material)
            if material_code:
                query = query.filter(Material.code.like(f"%{material_code}%"))
            if material_name:
                query = query.filter(Material.name.like(f"%{material_name}%"))
            if specification:
                query = query.filter(Material.specification.like(f"%{specification}%"))
            query = query.distinct()
        
        return query.count()
    
    @staticmethod
    def get_today_count(db: Session) -> int:
        """获取今日入库单数"""
        today = datetime.now().date()
        return db.query(StockInRecord).filter(
            func.date(StockInRecord.record_date) == today
        ).count()


class StockOutService:
    """出库服务"""
    
    @staticmethod
    def generate_record_no(db: Session) -> str:
        """生成出库单号"""
        today = datetime.now().strftime("%Y%m%d")
        prefix = f"CK{today}"
        count = db.query(StockOutRecord).filter(
            StockOutRecord.record_no.like(f"{prefix}%")
        ).count()
        return f"{prefix}{str(count + 1).zfill(4)}"
    
    @staticmethod
    def create(db: Session, data: StockOutRecordCreate) -> StockOutRecord:
        """创建出库单"""
        # 生成单号
        record_no = StockOutService.generate_record_no(db)
        
        # 计算总数量和总金额
        total_quantity = 0
        total_amount = Decimal("0.00")
        
        # 创建出库单
        record = StockOutRecord(
            record_no=record_no,
            warehouse_id=data.warehouse_id,
            receiver=data.receiver,
            operator=data.operator,
            remark=data.remark,
            record_date=data.record_date or datetime.now(),
            total_quantity=0,
            total_amount=Decimal("0.00")
        )
        db.add(record)
        db.flush()
        
        # 创建明细并更新库存
        for item_data in data.items:
            amount = Decimal(str(item_data.quantity)) * item_data.unit_price
            item = StockOutItem(
                record_id=record.id,
                material_id=item_data.material_id,
                quantity=item_data.quantity,
                unit_price=item_data.unit_price,
                amount=amount,
                remark=item_data.remark
            )
            db.add(item)
            
            # 更新库存
            StockService.decrease(db, data.warehouse_id, item_data.material_id, item_data.quantity, amount)
            
            total_quantity += item_data.quantity
            total_amount += amount
        
        # 更新出库单汇总
        record.total_quantity = total_quantity
        record.total_amount = total_amount
        
        db.commit()
        db.refresh(record)
        return record
    
    @staticmethod
    def get_by_id(db: Session, record_id: int) -> Optional[StockOutRecord]:
        """获取出库单"""
        return db.query(StockOutRecord).filter(StockOutRecord.id == record_id).first()
    
    @staticmethod
    def get_list(
        db: Session,
        skip: int = 0,
        limit: int = 100,
        warehouse_id: Optional[int] = None,
        material_code: Optional[str] = None,
        material_name: Optional[str] = None,
        specification: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> List[StockOutRecord]:
        """获取出库单列表"""
        query = db.query(StockOutRecord)
        
        if warehouse_id:
            query = query.filter(StockOutRecord.warehouse_id == warehouse_id)
        if start_date:
            query = query.filter(StockOutRecord.record_date >= start_date)
        if end_date:
            query = query.filter(StockOutRecord.record_date <= end_date)
        
        if material_code or material_name or specification:
            query = query.join(StockOutItem).join(Material)
            if material_code:
                query = query.filter(Material.code.like(f"%{material_code}%"))
            if material_name:
                query = query.filter(Material.name.like(f"%{material_name}%"))
            if specification:
                query = query.filter(Material.specification.like(f"%{specification}%"))
            query = query.distinct()
        
        return query.order_by(StockOutRecord.id.desc()).offset(skip).limit(limit).all()
    
    @staticmethod
    def get_count(
        db: Session,
        warehouse_id: Optional[int] = None,
        material_code: Optional[str] = None,
        material_name: Optional[str] = None,
        specification: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> int:
        """获取出库单总数"""
        query = db.query(StockOutRecord)
        
        if warehouse_id:
            query = query.filter(StockOutRecord.warehouse_id == warehouse_id)
        if start_date:
            query = query.filter(StockOutRecord.record_date >= start_date)
        if end_date:
            query = query.filter(StockOutRecord.record_date <= end_date)
        
        if material_code or material_name or specification:
            query = query.join(StockOutItem).join(Material)
            if material_code:
                query = query.filter(Material.code.like(f"%{material_code}%"))
            if material_name:
                query = query.filter(Material.name.like(f"%{material_name}%"))
            if specification:
                query = query.filter(Material.specification.like(f"%{specification}%"))
            query = query.distinct()
        
        return query.count()
    
    @staticmethod
    def get_today_count(db: Session) -> int:
        """获取今日出库单数"""
        today = datetime.now().date()
        return db.query(StockOutRecord).filter(
            func.date(StockOutRecord.record_date) == today
        ).count()
