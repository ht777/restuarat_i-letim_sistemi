from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, date, timedelta

from ..database import get_db
from ..models import Order, User, UserRole, Product, Table, StockMovement, PaymentMethod
from ..schemas import ReportSummaryRequest, AIAnalysisRequest
from .auth import get_current_user
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from services.ai_service import analyze_with_gemini

router = APIRouter(prefix="/api/reports", tags=["reports"])

@router.get("/summary")
def get_summary(start_date: Optional[str] = None, end_date: Optional[str] = None, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin raporları görebilir")
    
    # Tarih aralığı belirleme
    if start_date:
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d")
        except:
            start = datetime.combine(date.today(), datetime.min.time())
    else:
        start = datetime.combine(date.today(), datetime.min.time())
    
    if end_date:
        try:
            end = datetime.strptime(end_date, "%Y-%m-%d")
            end = datetime.combine(end.date(), datetime.max.time())
        except:
            end = datetime.combine(date.today(), datetime.max.time())
    else:
        end = datetime.combine(date.today(), datetime.max.time())
    
    # Genel istatistikler
    total_orders = db.query(Order).filter(
        Order.created_at >= start,
        Order.created_at <= end,
        Order.is_closed == True
    ).count()
    
    total_revenue = db.query(func.sum(Order.quantity * Order.unit_price)).filter(
        Order.created_at >= start,
        Order.created_at <= end,
        Order.is_closed == True
    ).scalar() or 0
    
    # Ödeme yöntemi dağılımı
    payment_stats = db.query(
        Order.payment_method,
        func.sum(Order.quantity * Order.unit_price).label('total')
    ).filter(
        Order.created_at >= start,
        Order.created_at <= end,
        Order.is_closed == True
    ).group_by(Order.payment_method).all()
    
    payment_distribution = {
        "cash": 0,
        "credit_card": 0
    }
    for stat in payment_stats:
        if stat[0] == PaymentMethod.CASH:
            payment_distribution["cash"] = float(stat[1] or 0)
        elif stat[0] == PaymentMethod.CREDIT_CARD:
            payment_distribution["credit_card"] = float(stat[1] or 0)
    
    # Garson performansı
    waiter_performance = db.query(
        User.id,
        User.full_name,
        func.count(Order.id).label('order_count'),
        func.sum(Order.quantity * Order.unit_price).label('total_revenue')
    ).join(Order, Order.waiter_id == User.id).filter(
        Order.created_at >= start,
        Order.created_at <= end,
        Order.is_closed == True,
        User.role == UserRole.WAITER
    ).group_by(User.id, User.full_name).all()
    
    waiter_stats = [
        {
            "id": w[0],
            "name": w[1],
            "order_count": w[2],
            "revenue": float(w[3] or 0)
        }
        for w in waiter_performance
    ]
    
    # En çok satılan ürünler
    top_products = db.query(
        Product.id,
        Product.name,
        func.sum(Order.quantity).label('total_quantity'),
        func.sum(Order.quantity * Order.unit_price).label('total_revenue')
    ).join(Order, Order.product_id == Product.id).filter(
        Order.created_at >= start,
        Order.created_at <= end,
        Order.is_closed == True
    ).group_by(Product.id, Product.name).order_by(func.sum(Order.quantity).desc()).limit(10).all()
    
    product_stats = [
        {
            "id": p[0],
            "name": p[1],
            "quantity": p[2],
            "revenue": float(p[3] or 0)
        }
        for p in top_products
    ]
    
    # Günlük satış trendi (son 7 gün)
    daily_sales = []
    for i in range(7):
        day = date.today() - timedelta(days=i)
        day_start = datetime.combine(day, datetime.min.time())
        day_end = datetime.combine(day, datetime.max.time())
        
        day_revenue = db.query(func.sum(Order.quantity * Order.unit_price)).filter(
            Order.created_at >= day_start,
            Order.created_at <= day_end,
            Order.is_closed == True
        ).scalar() or 0
        
        daily_sales.append({
            "date": day.strftime("%Y-%m-%d"),
            "revenue": float(day_revenue)
        })
    
    daily_sales.reverse()
    
    # Stok durumu
    low_stock_products = db.query(Product).filter(
        Product.stock_quantity < 10,
        Product.is_active == True
    ).all()
    
    stock_alerts = [
        {
            "id": p.id,
            "name": p.name,
            "quantity": p.stock_quantity
        }
        for p in low_stock_products
    ]
    
    return {
        "total_orders": total_orders,
        "total_revenue": float(total_revenue),
        "payment_distribution": payment_distribution,
        "waiter_performance": waiter_stats,
        "top_products": product_stats,
        "daily_sales": daily_sales,
        "stock_alerts": stock_alerts,
        "period": {
            "start": start.strftime("%Y-%m-%d"),
            "end": end.strftime("%Y-%m-%d")
        }
    }

@router.post("/ai-analysis")
def get_ai_analysis(request: AIAnalysisRequest, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Sadece admin AI analizi yapabilir")
    
    # Rapor verilerini al
    summary_data = get_summary(request.start_date, request.end_date, current_user, db)
    
    # AI analizi yap
    try:
        analysis = analyze_with_gemini(summary_data)
        return {"analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"AI analizi yapılamadı: {str(e)}")
