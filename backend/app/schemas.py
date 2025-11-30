from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    ADMIN = "ADMIN"
    WAITER = "WAITER"
    KITCHEN = "KITCHEN"

class PaymentMethod(str, Enum):
    CASH = "CASH"
    CREDIT_CARD = "CREDIT_CARD"
    NONE = "NONE"

class MovementType(str, Enum):
    SALE = "SALE"
    WASTE = "WASTE"
    PURCHASE = "PURCHASE"

class Token(BaseModel):
    access_token: str
    token_type: str
    role: str

class LoginRequest(BaseModel):
    username: Optional[str] = None
    password: Optional[str] = None
    pin_code: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: Optional[str]
    role: str
    full_name: Optional[str]
    pin_code: Optional[str]
    
    class Config:
        from_attributes = True

class TableResponse(BaseModel):
    id: int
    number: int
    capacity: int
    current_waiter_id: Optional[int]
    is_active: bool
    
    class Config:
        from_attributes = True

class TableCreate(BaseModel):
    number: int
    capacity: int

class TableUpdate(BaseModel):
    number: Optional[int] = None
    capacity: Optional[int] = None
    current_waiter_id: Optional[int] = None
    is_active: Optional[bool] = None

class CloseTableRequest(BaseModel):
    payment_method: PaymentMethod

class TransferTableRequest(BaseModel):
    source_table_id: int
    target_table_id: int

class CategoryResponse(BaseModel):
    id: int
    name: str
    is_active: bool
    
    class Config:
        from_attributes = True

class CategoryCreate(BaseModel):
    name: str

class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    is_active: Optional[bool] = None

class ProductResponse(BaseModel):
    id: int
    name: str
    category_id: int
    price: float
    stock_quantity: int
    is_active: bool
    
    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    name: str
    category_id: int
    price: float
    stock_quantity: int = 0

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    category_id: Optional[int] = None
    price: Optional[float] = None
    stock_quantity: Optional[int] = None
    is_active: Optional[bool] = None

class OrderResponse(BaseModel):
    id: int
    table_id: int
    product_id: int
    waiter_id: int
    quantity: int
    unit_price: float
    payment_method: str
    is_closed: bool
    closed_at: Optional[datetime]
    created_at: datetime
    
    class Config:
        from_attributes = True

class OrderCreate(BaseModel):
    table_id: int
    product_id: int
    quantity: int

class StockMovementResponse(BaseModel):
    id: int
    product_id: int
    quantity: int
    movement_type: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class StockMovementCreate(BaseModel):
    product_id: int
    quantity: int
    movement_type: MovementType

class UserCreate(BaseModel):
    full_name: str
    role: UserRole = UserRole.WAITER

class ReportSummaryRequest(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None

class AIAnalysisRequest(BaseModel):
    start_date: Optional[str] = None
    end_date: Optional[str] = None
