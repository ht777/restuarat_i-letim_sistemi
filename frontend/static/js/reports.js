checkAuth();

let startDate = new Date().toISOString().split('T')[0];
let endDate = new Date().toISOString().split('T')[0];
let salesChart = null;
let paymentChart = null;

loadReportData();

function setPeriod(period) {
    const today = new Date();
    endDate = today.toISOString().split('T')[0];
    
    switch(period) {
        case 'today':
            startDate = endDate;
            break;
        case 'week':
            const weekAgo = new Date(today);
            weekAgo.setDate(today.getDate() - 7);
            startDate = weekAgo.toISOString().split('T')[0];
            break;
        case 'month':
            const monthAgo = new Date(today);
            monthAgo.setMonth(today.getMonth() - 1);
            startDate = monthAgo.toISOString().split('T')[0];
            break;
    }
    
    loadReportData();
}

async function loadReportData() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`/api/reports/summary?start_date=${startDate}&end_date=${endDate}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (!response.ok) {
            throw new Error('Rapor verileri alınamadı');
        }
        
        const data = await response.json();
        
        // KPI'ları güncelle
        document.getElementById('totalRevenue').textContent = `${data.total_revenue.toFixed(2)} ₺`;
        document.getElementById('totalOrders').textContent = data.total_orders;
        document.getElementById('cashPayment').textContent = `${data.payment_distribution.cash.toFixed(2)} ₺`;
        document.getElementById('cardPayment').textContent = `${data.payment_distribution.credit_card.toFixed(2)} ₺`;
        
        // Garson performansı
        const waiterStats = document.getElementById('waiterStats');
        waiterStats.innerHTML = '';
        data.waiter_performance.forEach(waiter => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${waiter.name || 'Bilinmiyor'}</td>
                <td>${waiter.order_count}</td>
                <td>${waiter.revenue.toFixed(2)} ₺</td>
            `;
            waiterStats.appendChild(row);
        });
        
        // Ürün istatistikleri
        const productStats = document.getElementById('productStats');
        productStats.innerHTML = '';
        data.top_products.forEach(product => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${product.name}</td>
                <td>${product.quantity}</td>
                <td>${product.revenue.toFixed(2)} ₺</td>
            `;
            productStats.appendChild(row);
        });
        
        // Grafikleri güncelle
        renderCharts(data);
    } catch (error) {
        console.error('Rapor yükleme hatası:', error);
        showToast('Rapor verileri yüklenemedi', 'error');
    }
}

function renderCharts(data) {
    // Satış Trendi Grafiği
    if (salesChart) {
        salesChart.destroy();
    }
    
    const salesOptions = {
        series: [{
            name: 'Ciro',
            data: data.daily_sales.map(d => d.revenue)
        }],
        chart: {
            type: 'area',
            height: 300,
            toolbar: { show: false }
        },
        dataLabels: { enabled: false },
        stroke: { curve: 'smooth' },
        xaxis: {
            categories: data.daily_sales.map(d => d.date),
            labels: {
                formatter: function(value) {
                    return new Date(value).toLocaleDateString('tr-TR', { day: 'numeric', month: 'short' });
                }
            }
        },
        yaxis: {
            labels: {
                formatter: function(value) {
                    return value.toFixed(0) + ' ₺';
                }
            }
        },
        tooltip: {
            y: {
                formatter: function(value) {
                    return value.toFixed(2) + ' ₺';
                }
            }
        },
        colors: ['#3b82f6']
    };
    
    salesChart = new ApexCharts(document.querySelector('#salesChart'), salesOptions);
    salesChart.render();
    
    // Ödeme Dağılımı Grafiği
    if (paymentChart) {
        paymentChart.destroy();
    }
    
    const paymentOptions = {
        series: [data.payment_distribution.cash, data.payment_distribution.credit_card],
        chart: {
            type: 'pie',
            height: 300
        },
        labels: ['Nakit', 'Kredi Kartı'],
        colors: ['#f59e0b', '#06b6d4'],
        legend: {
            position: 'bottom'
        },
        tooltip: {
            y: {
                formatter: function(value) {
                    return value.toFixed(2) + ' ₺';
                }
            }
        }
    };
    
    paymentChart = new ApexCharts(document.querySelector('#paymentChart'), paymentOptions);
    paymentChart.render();
}

async function getAIAnalysis() {
    const token = localStorage.getItem('token');
    const analysisDiv = document.getElementById('aiAnalysis');
    
    analysisDiv.innerHTML = '⌛ Analiz yapılıyor, lütfen bekleyin...';
    
    try {
        const response = await fetch('/api/reports/ai-analysis', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                start_date: startDate,
                end_date: endDate
            })
        });
        
        if (!response.ok) {
            throw new Error('AI analizi yapılamadı');
        }
        
        const data = await response.json();
        analysisDiv.innerHTML = data.analysis;
    } catch (error) {
        console.error('AI analiz hatası:', error);
        analysisDiv.innerHTML = '❌ AI analizi yapılırken bir hata oluştu. Lütfen GEMINI_API_KEY ortam değişkeninin tanımlı olduğundan emin olun.';
    }
}
