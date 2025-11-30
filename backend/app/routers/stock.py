from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import StockMovement, Product, User, UserRole
from ..schemas import StockMovementResponse, StockMovementCreate
from .auth import get_current_user

router = APIRouter(prefix="/api/stock", tags=["stock"])

@router.get("/movements", response_model=List[StockMovementResponse])
def get_stock_movements(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin stok hareketlerini görebilir")
    
    movements = db.query(StockMovement).order_by(StockMovement.created_at.desc()).limit(100).all()
    return movements

@router.post("/movement", response_model=StockMovementResponse)
def create_stock_movement(movement: StockMovementCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin stok hareketi ekleyebilir")
    
    # Ürün kontrolü
    product = db.query(Product).filter(Product.id == movement.product_id).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ürün bulunamadı")
    
    # Stok hareketi kaydet
    db_movement = StockMovement(**movement.dict())
    db.add(db_movement)
    
    # Ürün stoğunu güncelle
    product.stock_quantity += movement.quantity
    
    db.commit()
    db.refresh(db_movement)
    return db_movement
