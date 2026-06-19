"""
数据库初始化脚本
创建表结构并插入初始数据
"""
import sys
import os

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, Base, SessionLocal
from app.models import (
    User, Warehouse, Material, MaterialCategory, MeasureUnit,
    Stock, StockInRecord, StockInItem, StockOutRecord, StockOutItem
)
from app.utils.security import get_password_hash


def init_database():
    """初始化数据库"""
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成！")
    
    # 创建初始数据
    db = SessionLocal()
    try:
        # 检查是否已有管理员用户
        admin = db.query(User).filter(User.username == "admin").first()
        if not admin:
            print("正在创建管理员账户...")
            admin = User(
                username="admin",
                hashed_password=get_password_hash("123456"),
                real_name="系统管理员",
                role="admin",
                is_active=True
            )
            db.add(admin)
            
            # 创建普通用户
            user = User(
                username="user",
                hashed_password=get_password_hash("123456"),
                real_name="仓库管理员",
                role="user",
                is_active=True
            )
            db.add(user)
            db.commit()
            print("用户账户创建完成！")
        
        # 检查是否已有计量单位
        unit_count = db.query(MeasureUnit).count()
        if unit_count == 0:
            print("正在创建初始计量单位...")
            units = [
                MeasureUnit(code="PCS", name="个", description="计件单位"),
                MeasureUnit(code="SET", name="套", description="成套单位"),
                MeasureUnit(code="BOX", name="箱", description="包装单位"),
                MeasureUnit(code="KG", name="千克", description="重量单位"),
                MeasureUnit(code="M", name="米", description="长度单位"),
                MeasureUnit(code="L", name="升", description="容量单位"),
                MeasureUnit(code="ROLL", name="卷", description="卷装单位"),
                MeasureUnit(code="BAG", name="袋", description="袋装单位"),
            ]
            db.add_all(units)
            db.commit()
            print("计量单位创建完成！")
        
        # 检查是否已有物料分类
        category_count = db.query(MaterialCategory).count()
        if category_count == 0:
            print("正在创建初始物料分类...")
            categories = [
                MaterialCategory(code="RAW", name="原材料", description="生产原材料"),
                MaterialCategory(code="SEMI", name="半成品", description="半成品物料"),
                MaterialCategory(code="PROD", name="成品", description="成品物料"),
                MaterialCategory(code="PACK", name="包装材料", description="包装用材料"),
                MaterialCategory(code="TOOL", name="工具耗材", description="工具及耗材"),
                MaterialCategory(code="OFFICE", name="办公用品", description="办公用品"),
            ]
            db.add_all(categories)
            db.commit()
            print("物料分类创建完成！")
        
        # 检查是否已有仓库
        warehouse_count = db.query(Warehouse).count()
        if warehouse_count == 0:
            print("正在创建初始仓库...")
            warehouses = [
                Warehouse(
                    code="WH001",
                    name="主仓库",
                    location="A区1号楼",
                    manager="张三",
                    phone="13800138001",
                    description="公司主仓库，存放主要物资"
                ),
                Warehouse(
                    code="WH002",
                    name="原料仓库",
                    location="B区2号楼",
                    manager="李四",
                    phone="13800138002",
                    description="原材料专用仓库"
                ),
                Warehouse(
                    code="WH003",
                    name="成品仓库",
                    location="C区3号楼",
                    manager="王五",
                    phone="13800138003",
                    description="成品存放仓库"
                ),
            ]
            db.add_all(warehouses)
            db.commit()
            print("仓库创建完成！")
        
        # 检查是否已有物料
        material_count = db.query(Material).count()
        if material_count == 0:
            print("正在创建示例物料...")
            # 获取分类和单位
            raw_cat = db.query(MaterialCategory).filter(MaterialCategory.code == "RAW").first()
            prod_cat = db.query(MaterialCategory).filter(MaterialCategory.code == "PROD").first()
            pcs_unit = db.query(MeasureUnit).filter(MeasureUnit.code == "PCS").first()
            kg_unit = db.query(MeasureUnit).filter(MeasureUnit.code == "KG").first()
            box_unit = db.query(MeasureUnit).filter(MeasureUnit.code == "BOX").first()
            
            materials = [
                Material(
                    code="M001",
                    name="螺丝钉",
                    specification="M6*20",
                    category_id=raw_cat.id if raw_cat else None,
                    unit_id=pcs_unit.id if pcs_unit else None,
                    unit_price=0.5,
                    min_stock=1000,
                    max_stock=10000,
                    description="六角螺丝钉"
                ),
                Material(
                    code="M002",
                    name="钢板",
                    specification="2mm厚度",
                    category_id=raw_cat.id if raw_cat else None,
                    unit_id=kg_unit.id if kg_unit else None,
                    unit_price=8.5,
                    min_stock=500,
                    max_stock=5000,
                    description="冷轧钢板"
                ),
                Material(
                    code="M003",
                    name="电机",
                    specification="220V/50Hz",
                    category_id=prod_cat.id if prod_cat else None,
                    unit_id=pcs_unit.id if pcs_unit else None,
                    unit_price=350.00,
                    min_stock=50,
                    max_stock=500,
                    description="交流电机"
                ),
                Material(
                    code="M004",
                    name="轴承",
                    specification="6205-2RS",
                    category_id=raw_cat.id if raw_cat else None,
                    unit_id=pcs_unit.id if pcs_unit else None,
                    unit_price=25.00,
                    min_stock=200,
                    max_stock=2000,
                    description="深沟球轴承"
                ),
                Material(
                    code="M005",
                    name="包装纸箱",
                    specification="60*40*40cm",
                    category_id=db.query(MaterialCategory).filter(MaterialCategory.code == "PACK").first().id if db.query(MaterialCategory).filter(MaterialCategory.code == "PACK").first() else None,
                    unit_id=box_unit.id if box_unit else None,
                    unit_price=5.00,
                    min_stock=100,
                    max_stock=1000,
                    description="标准包装纸箱"
                ),
            ]
            db.add_all(materials)
            db.commit()
            print("示例物料创建完成！")
        
        print("=" * 50)
        print("数据库初始化完成！")
        print("=" * 50)
        print("默认账户信息：")
        print("  管理员账户: admin / 123456")
        print("  普通用户: user / 123456")
        print("=" * 50)
        
    except Exception as e:
        print(f"初始化失败: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_database()
