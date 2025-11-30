from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime, date

from ..database import get_db
from ..models import Order, User, UserRole, Product, Table, StockMovement, MovementType
from ..schemas import OrderResponse, OrderCreate
from .auth import get_current_user

router = APIRouter(prefix="/api/orders", tags=["orders"])

@router.get("/", response_model=List[OrderResponse])
def get_orders(date_filter: Optional[str] = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Order)
    
    # Tarih filtresi (varsayılan: bugün)
    if date_filter:
        try:
            filter_date = datetime.strptime(date_filter, "%Y-%m-%d").date()
        except:
            filter_date = date.today()
    else:
        filter_date = date.today()
    
    query = query.filter(
        Order.created_at >= datetime.combine(filter_date, datetime.min.time()),
        Order.created_at < datetime.combine(filter_date, datetime.max.time())
    )
    
    # Garson sadece kendi siparişlerini görür
    if current_user.role == UserRole.WAITER:
        query = query.filter(Order.waiter_id == current_user.id)
    
    orders = query.order_by(Order.created_at.desc()).all()
    return orders

@router.post("/", response_model=OrderResponse)
def create_order(order: OrderCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Ürün kontrolü
    product = db.query(Product).filter(Product.id == order.product_id).first()
    if not product or not product.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ürün bulunamadı")
    
    # Masa kontrolü
    table = db.query(Table).filter(Table.id == order.table_id).first()
    if not table or not table.is_active:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Masa bulunamadı")
    
    # İlk sipariş ise masayı aç ve garson ata
    if table.current_waiter_id is None:
        table.current_waiter_id = current_user.id
    
    # Garson kontrolü: Sadece kendi masasına sipariş ekleyebilir
    if current_user.role == UserRole.WAITER and table.current_waiter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bu masa başka bir garsona ait")
    
    # Sipariş oluştur
    db_order = Order(
        table_id=order.table_id,
        product_id=order.product_id,
        waiter_id=current_user.id,
        quantity=order.quantity,
        unit_price=product.price
    )
    
    db.add(db_order)
    
    # Stok düşür
    if product.stock_quantity >= order.quantity:
        product.stock_quantity -= order.quantity
        
        # Stok hareketi kaydet
        stock_movement = StockMovement(
            product_id=product.id,
            quantity=-order.quantity,
            movement_type=MovementType.SALE
        )
        db.add(stock_movement)
    
    db.commit()
    db.refresh(db_order)
    return db_order

@router.delete("/{order_id}")
def delete_order(order_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Sipariş bulunamadı")
    
    # Garson sadece kendi siparişini iptal edebilir
    if current_user.role == UserRole.WAITER and order.waiter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bu sipariş size ait değil")
    
    # Kapanmış sipariş iptal edilemez
    if order.is_closed:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Kapanmış sipariş iptal edilemez")
    
    # Stok geri ekle
    product = db.query(Product).filter(Product.id == order.product_id).first()
    if product:
        product.stock_quantity += order.quantity
        
        # Stok hareketi kaydet
        stock_movement = StockMovement(
            product_id=product.id,
            quantity=order.quantity,
            movement_type=MovementType.PURCHASE
        )
        db.add(stock_movement)
    
    db.delete(order)
    db.commit()
    
    return {"message": "Sipariş başarıyla iptal edildi"}
