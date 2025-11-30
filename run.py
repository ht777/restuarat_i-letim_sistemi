#!/usr/bin/env python3
import os
import sys
import time
import subprocess
import webbrowser
from pathlib import Path

def main():
    print("🍽️ Restoran İşletim Sistemi Başlatılıyor...\n")
    
    # Backend dizinine geç
    backend_dir = Path(__file__).parent / "backend"
    os.chdir(backend_dir)
    
    # Veritabanı kontrolü
    db_file = Path("restoran.db")
    if not db_file.exists():
        print("⚠️ Veritabanı bulunamadı!")
        print("🔧 Lütfen önce 'python3 init_db.py' komutunu çalıştırın.\n")
        response = input("Veritabanını şimdi oluşturmak ister misiniz? (e/h): ")
        if response.lower() == 'e':
            os.chdir(Path(__file__).parent)
            subprocess.run([sys.executable, "init_db.py"])
            os.chdir(backend_dir)
        else:
            print("❌ Çıkılıyor...")
            return
    
    print("🚀 Sunucu başlatılıyor...")
    print("🌐 Adres: http://localhost:8000")
    print("📚 API Dokümantasyonu: http://localhost:8000/docs")
    print("\n⚠️ Not: Bu localhost, kodun çalıştığı bilgisayara aittir.")
    print("   Kendi bilgisayarınızda kullanmak için projeyi kendi sisteminize kurmalısınız.\n")
    print("🛑 Durdurmak için: Ctrl+C\n")
    
    # Uvicorn'u başlat
    try:
        # Tarayıcıyı 2 saniye sonra aç
        def open_browser():
            time.sleep(2)
            webbrowser.open('http://localhost:8000/login.html')
        
        import threading
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # Uvicorn başlat
        subprocess.run([
            sys.executable, "-m", "uvicorn",
            "main:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Restoran İşletim Sistemi kapatıldı. Görüşmek üzere!")

if __name__ == "__main__":
    main()
