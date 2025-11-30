checkAuth();

let currentTableId = null;
let tables = [];
let orders = [];
let products = [];

loadData();

async function loadData() {
    const token = localStorage.getItem('token');
    
    try {
        // Masaları yükle
        const tablesRes = await fetch('/api/tables/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        tables = await tablesRes.json();
        
        // Bugünkü siparişleri yükle
        const today = new Date().toISOString().split('T')[0];
        const ordersRes = await fetch(`/api/orders/?date_filter=${today}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        orders = await ordersRes.json();
        
        // Ürünleri yükle
        const productsRes = await fetch('/api/products/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        products = await productsRes.json();
        
        renderTables();
    } catch (error) {
        console.error('Veri yükleme hatası:', error);
    }
}

function renderTables() {
    const grid = document.getElementById('tablesGrid');
    grid.innerHTML = '';
    
    tables.forEach(table => {
        const isOccupied = table.current_waiter_id !== null;
        const card = document.createElement('div');
        card.className = `glass-card text-center cursor-pointer hover:shadow-xl transition-shadow ${
            isOccupied ? 'bg-red-100' : 'bg-green-100'
        }`;
        
        card.innerHTML = `
            <div class="text-4xl mb-2">${isOccupied ? '🔴' : '🟫'}</div>
            <div class="font-bold text-lg">Masa ${table.number}</div>
            <div class="text-sm text-gray-600">${table.capacity} Kişilik</div>
            <div class="text-sm mt-2">${isOccupied ? 'Dolu' : 'Boş'}</div>
        `;
        
        if (isOccupied) {
            card.onclick = () => showTableDetails(table.id);
        }
        
        grid.appendChild(card);
    });
}

async function showTableDetails(tableId) {
    currentTableId = tableId;
    const table = tables.find(t => t.id === tableId);
    const token = localStorage.getItem('token');
    const role = localStorage.getItem('role');
    
    // Garson kontrolü
    if (role === 'WAITER') {
        const userRes = await fetch('/api/auth/me', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const user = await userRes.json();
        
        if (table.current_waiter_id !== user.id) {
            showToast('Bu masa başka bir garsona ait!', 'error');
            return;
        }
    }
    
    // Masa siparişlerini al
    const tableOrders = orders.filter(o => o.table_id === tableId && !o.is_closed);
    
    document.getElementById('modalTitle').textContent = `Masa ${table.number} - Hesap Detayı`;
    
    const ordersList = document.getElementById('ordersList');
    ordersList.innerHTML = '';
    
    let total = 0;
    
    tableOrders.forEach(order => {
        const product = products.find(p => p.id === order.product_id);
        const itemTotal = order.quantity * order.unit_price;
        total += itemTotal;
        
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${product ? product.name : 'Bilinmiyor'}</td>
            <td>${order.quantity}</td>
            <td>${order.unit_price.toFixed(2)} ₺</td>
            <td>${itemTotal.toFixed(2)} ₺</td>
        `;
        ordersList.appendChild(row);
    });
    
    document.getElementById('totalAmount').textContent = `${total.toFixed(2)} ₺`;
    document.getElementById('tableModal').showModal();
}

async function closeTable(paymentMethod) {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`/api/tables/${currentTableId}/close`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ payment_method: paymentMethod })
        });
        
        if (response.ok) {
            showToast('Masa başarıyla kapatıldı!', 'success');
            document.getElementById('tableModal').close();
            loadData();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Masa kapatılamadı', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}
