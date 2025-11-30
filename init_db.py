#!/usr/bin/env python3
import sys
import os

# Backend dizinini Python path'ine ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.database import Base, engine, SessionLocal
from app.models import User, Table, Category, Product, UserRole
from app.routers.auth import get_password_hash

def init_database():
    print("🔧 Veritabanı oluşturuluyor...")
    
    # Tüm tabloları oluştur
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Varsayılan admin kullanıcısını kontrol et
        existing_admin = db.query(User).filter(User.username == "admin").first()
        if not existing_admin:
            admin_user = User(
                username="admin",
                password_hash=get_password_hash("admin123"),
                role=UserRole.ADMIN,
                full_name="Sistem Yöneticisi"
            )
            db.add(admin_user)
            print("✅ Admin kullanıcısı oluşturuldu (username: admin, password: admin123)")
        else:
            print("ℹ️ Admin kullanıcısı zaten mevcut")
        
        # Örnek kategoriler
        categories_data = [
            {"name": "Ana Yemekler"},
            {"name": "Başlangıçlar"},
            {"name": "Tatlılar"},
            {"name": "İçecekler"},
            {"name": "Salatalar"}
        ]
        
        for cat_data in categories_data:
            existing_cat = db.query(Category).filter(Category.name == cat_data["name"]).first()
            if not existing_cat:
                category = Category(**cat_data)
                db.add(category)
        
        db.commit()
        print("✅ Kategoriler oluşturuldu")
        
        # Örnek ürünler
        categories = db.query(Category).all()
        cat_map = {cat.name: cat.id for cat in categories}
        
        products_data = [
            {"name": "Köfte", "category_id": cat_map.get("Ana Yemekler"), "price": 85.0, "stock_quantity": 50},
            {"name": "Tavuk Şinitzel", "category_id": cat_map.get("Ana Yemekler"), "price": 95.0, "stock_quantity": 30},
            {"name": "Izgara Balık", "category_id": cat_map.get("Ana Yemekler"), "price": 120.0, "stock_quantity": 20},
            {"name": "Çorba", "category_id": cat_map.get("Başlangıçlar"), "price": 25.0, "stock_quantity": 100},
            {"name": "Sigara Böreği", "category_id": cat_map.get("Başlangıçlar"), "price": 35.0, "stock_quantity": 40},
            {"name": "Kazandibi", "category_id": cat_map.get("Tatlılar"), "price": 40.0, "stock_quantity": 25},
            {"name": "Baklava", "category_id": cat_map.get("Tatlılar"), "price": 45.0, "stock_quantity": 30},
            {"name": "Ayran", "category_id": cat_map.get("İçecekler"), "price": 10.0, "stock_quantity": 200},
            {"name": "Kola", "category_id": cat_map.get("İçecekler"), "price": 15.0, "stock_quantity": 150},
            {"name": "Çoban Salata", "category_id": cat_map.get("Salatalar"), "price": 30.0, "stock_quantity": 50}
        ]
        
        for prod_data in products_data:
            if prod_data["category_id"]:
                existing_prod = db.query(Product).filter(
                    Product.name == prod_data["name"],
                    Product.category_id == prod_data["category_id"]
                ).first()
                if not existing_prod:
                    product = Product(**prod_data)
                    db.add(product)
        
        db.commit()
        print("✅ Ürünler oluşturuldu")
        
        # Örnek masalar (10 adet)
        for i in range(1, 11):
            existing_table = db.query(Table).filter(Table.number == i).first()
            if not existing_table:
                table = Table(number=i, capacity=4)
                db.add(table)
        
        db.commit()
        print("✅ Masalar oluşturuldu (1-10)")
        
        print("\n✨ Veritabanı başarıyla hazırlandı!")
        print("\n🔑 Giriş Bilgileri:")
        print("   Admin: username=admin, password=admin123")
        print("\n🚀 Sistemi başlatmak için: python3 run.py")
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_database()
