import google.generativeai as genai
import os
import json

# Gemini API ayarları
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def analyze_with_gemini(report_data: dict) -> str:
    """
    Rapor verilerini Gemini ile analiz eder ve Türkçe stratejik öneriler döndürür.
    """
    if not GEMINI_API_KEY:
        return "⚠️ AI analizi için GEMINI_API_KEY ortam değişkeni tanımlanmalıdır. Lütfen API key'inizi ekleyerek AI destekli analizlerden yararlanın."
    
    try:
        # Veriyi metne dönüştür
        prompt = f"""
Sen bir restoran yönetim uzmanısın. Aşağıdaki restoran performans verilerini analiz et ve stratejik öneriler sun:

## Finansal Durum
- Toplam Ciro: {report_data['total_revenue']:.2f} TL
- Toplam Sipariş: {report_data['total_orders']} adet
- Nakit Ödeme: {report_data['payment_distribution']['cash']:.2f} TL
- Kredi Kartı: {report_data['payment_distribution']['credit_card']:.2f} TL

## Garson Performansı
{json.dumps(report_data['waiter_performance'], indent=2, ensure_ascii=False)}

## En Çok Satan Ürünler
{json.dumps(report_data['top_products'], indent=2, ensure_ascii=False)}

## Günlük Satış Trendi
{json.dumps(report_data['daily_sales'], indent=2, ensure_ascii=False)}

## Stok Uyarıları
{json.dumps(report_data['stock_alerts'], indent=2, ensure_ascii=False)}

Lütfen aşağıdaki konularda Türkçe, maddeler halinde kısa ve net öneriler sun:

1. 📊 Finansal Değerlendirme
2. 👥 Garson Performansı
3. 🍽️ Ürün Stratejisi
4. 📦 Stok Yönetimi
5. 🚀 Büyüme Fırsatları

Her madde için emoji kullan ve kısa (çok uzun olmayan) açıklamalar yaz.
"""
        
        model = genai.GenerativeModel('gemini-pro')
        response = model.generate_content(prompt)
        
        return response.text
    
    except Exception as e:
        return f"❌ AI analizi yapılırken hata oluştu: {str(e)}\n\nLütfen GEMINI_API_KEY'in doğru olduğundan emin olun."
