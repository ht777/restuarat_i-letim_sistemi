from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import random
import string

from ..database import get_db
from ..models import User, UserRole
from ..schemas import UserResponse, UserCreate
from .auth import get_current_user

router = APIRouter(prefix="/api/users", tags=["users"])

def generate_pin():
    """4 haneli rastgele PIN oluştur"""
    return ''.join(random.choices(string.digits, k=4))

@router.get("/", response_model=List[UserResponse])
def get_users(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin garsonları görebilir")
    
    users = db.query(User).filter(User.role == UserRole.WAITER).all()
    return users

@router.post("/", response_model=UserResponse)
def create_user(user: UserCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin garson ekleyebilir")
    
    # Benzersiz PIN oluştur
    pin_code = generate_pin()
    while db.query(User).filter(User.pin_code == pin_code).first():
        pin_code = generate_pin()
    
    db_user = User(
        full_name=user.full_name,
        role=user.role,
        pin_code=pin_code
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.delete("/{user_id}")
def delete_user(user_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin garson silebilir")
    
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Kullanıcı bulunamadı")
    
    if db_user.role == UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Admin kullanıcı silinemez")
    
    db.delete(db_user)
    db.commit()
    
    return {"message": "Kullanıcı başarıyla silindi"}
