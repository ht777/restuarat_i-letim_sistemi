from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from ..models import Table, User, UserRole, Order, PaymentMethod
from ..schemas import TableResponse, TableCreate, TableUpdate, CloseTableRequest, TransferTableRequest
from .auth import get_current_user
from datetime import datetime

router = APIRouter(prefix="/api/tables", tags=["tables"])

@router.get("/", response_model=List[TableResponse])
def get_tables(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role == UserRole.WAITER:
        # Garson sadece kendi masalarını görür
        tables = db.query(Table).filter(
            (Table.current_waiter_id == current_user.id) | (Table.current_waiter_id == None)
        ).all()
    else:
        tables = db.query(Table).all()
    return tables

@router.post("/", response_model=TableResponse)
def create_table(table: TableCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin masa ekleyebilir")
    
    # Masa numarası kontrolü
    existing_table = db.query(Table).filter(Table.number == table.number).first()
    if existing_table:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Bu masa numarası zaten var")
    
    db_table = Table(**table.dict())
    db.add(db_table)
    db.commit()
    db.refresh(db_table)
    return db_table

@router.put("/{table_id}", response_model=TableResponse)
def update_table(table_id: int, table: TableUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin masa düzenleyebilir")
    
    db_table = db.query(Table).filter(Table.id == table_id).first()
    if not db_table:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Masa bulunamadı")
    
    for key, value in table.dict(exclude_unset=True).items():
        setattr(db_table, key, value)
    
    db.commit()
    db.refresh(db_table)
    return db_table

@router.post("/{table_id}/close")
def close_table(table_id: int, close_data: CloseTableRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_table = db.query(Table).filter(Table.id == table_id).first()
    if not db_table:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Masa bulunamadı")
    
    # Garson kontrolü
    if current_user.role == UserRole.WAITER and db_table.current_waiter_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bu masa sizin değil")
    
    # Açık siparişleri kapat
    open_orders = db.query(Order).filter(
        Order.table_id == table_id,
        Order.is_closed == False
    ).all()
    
    for order in open_orders:
        order.is_closed = True
        order.closed_at = datetime.utcnow()
        order.payment_method = PaymentMethod[close_data.payment_method.value]
    
    # Masayı boşalt
    db_table.current_waiter_id = None
    
    db.commit()
    
    return {"message": "Masa başarıyla kapatıldı", "total_orders": len(open_orders)}

@router.post("/transfer")
def transfer_table(transfer_data: TransferTableRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin masa taşıyabilir")
    
    source_table = db.query(Table).filter(Table.id == transfer_data.source_table_id).first()
    target_table = db.query(Table).filter(Table.id == transfer_data.target_table_id).first()
    
    if not source_table or not target_table:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Masa bulunamadı")
    
    # Kaynak masadaki açık siparişleri hedef masaya taşı
    open_orders = db.query(Order).filter(
        Order.table_id == transfer_data.source_table_id,
        Order.is_closed == False
    ).all()
    
    for order in open_orders:
        order.table_id = transfer_data.target_table_id
    
    # Hedef masaya garson ata (eğer boşsa)
    if target_table.current_waiter_id is None:
        target_table.current_waiter_id = source_table.current_waiter_id
    
    # Kaynak masayı boşalt
    source_table.current_waiter_id = None
    
    db.commit()
    
    return {"message": "Masa başarıyla taşındı", "transferred_orders": len(open_orders)}
