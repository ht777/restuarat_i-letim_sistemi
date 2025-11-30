from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
import os

from app.routers import auth, tables, orders, products, categories, users, reports, stock

app = FastAPI(title="Restoran İşletim Sistemi", version="1.0.0")

# CORS ayarları
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# API root endpoint
@app.get("/api")
def root():
    return {
        "message": "Restoran İşletim Sistemi API",
        "version": "1.0.0",
        "docs": "/docs"
    }

# Router'ları ekle
app.include_router(auth.router)
app.include_router(tables.router)
app.include_router(orders.router)
app.include_router(products.router)
app.include_router(categories.router)
app.include_router(users.router)
app.include_router(reports.router)
app.include_router(stock.router)

# Static dosyaları serve et (en sona ekle)
static_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "static")
app.mount("/", StaticFiles(directory=static_path, html=True), name="static")
