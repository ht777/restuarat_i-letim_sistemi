checkAuth();

loadData();

async function loadData() {
    const token = localStorage.getItem('token');
    
    try {
        // Masaları yükle
        const tablesRes = await fetch('/api/tables/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const tables = await tablesRes.json();
        
        const tableSelect = document.getElementById('tableSelect');
        tableSelect.innerHTML = '<option value="">Masa Seçin</option>';
        tables.forEach(table => {
            const option = document.createElement('option');
            option.value = table.id;
            option.textContent = `Masa ${table.number}`;
            tableSelect.appendChild(option);
        });
        
        // Ürünleri yükle
        const productsRes = await fetch('/api/products/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const products = await productsRes.json();
        
        const productSelect = document.getElementById('productSelect');
        productSelect.innerHTML = '<option value="">Ürün Seçin</option>';
        products.forEach(product => {
            const option = document.createElement('option');
            option.value = product.id;
            option.textContent = `${product.name} (${product.price.toFixed(2)} ₺)`;
            option.dataset.price = product.price;
            productSelect.appendChild(option);
        });
        
        // Siparişleri yükle
        loadOrders();
    } catch (error) {
        console.error('Veri yükleme hatası:', error);
    }
}

async function loadOrders() {
    const token = localStorage.getItem('token');
    const today = new Date().toISOString().split('T')[0];
    
    try {
        const ordersRes = await fetch(`/api/orders/?date_filter=${today}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const orders = await ordersRes.json();
        
        // Ürün ve masa bilgilerini al
        const productsRes = await fetch('/api/products/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const products = await productsRes.json();
        
        const tablesRes = await fetch('/api/tables/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const tables = await tablesRes.json();
        
        const ordersList = document.getElementById('ordersList');
        ordersList.innerHTML = '';
        
        orders.forEach(order => {
            const product = products.find(p => p.id === order.product_id);
            const table = tables.find(t => t.id === order.table_id);
            const total = order.quantity * order.unit_price;
            
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${table ? table.number : '-'}</td>
                <td>${product ? product.name : 'Bilinmiyor'}</td>
                <td>${order.quantity}</td>
                <td>${order.unit_price.toFixed(2)} ₺</td>
                <td>${total.toFixed(2)} ₺</td>
                <td><span class="badge ${order.is_closed ? 'badge-success' : 'badge-warning'}">
                    ${order.is_closed ? 'Kapandı' : 'Açık'}
                </span></td>
                <td>
                    ${!order.is_closed ? `<button class="btn btn-sm btn-error" onclick="deleteOrder(${order.id})">Sil</button>` : ''}
                </td>
            `;
            ordersList.appendChild(row);
        });
    } catch (error) {
        console.error('Siparişler yüklenemedi:', error);
    }
}

async function createOrder() {
    const token = localStorage.getItem('token');
    const tableId = document.getElementById('tableSelect').value;
    const productId = document.getElementById('productSelect').value;
    const quantity = parseInt(document.getElementById('quantity').value);
    
    if (!tableId || !productId || quantity < 1) {
        showToast('Lütfen tüm alanları doldurun', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/orders/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                table_id: parseInt(tableId),
                product_id: parseInt(productId),
                quantity: quantity
            })
        });
        
        if (response.ok) {
            showToast('Sipariş başarıyla eklendi!', 'success');
            document.getElementById('quantity').value = 1;
            loadOrders();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Sipariş eklenemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}

async function deleteOrder(orderId) {
    if (!confirm('Bu siparişi silmek istediğinize emin misiniz?')) {
        return;
    }
    
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`/api/orders/${orderId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${token}`
            }
        });
        
        if (response.ok) {
            showToast('Sipariş iptal edildi', 'success');
            loadOrders();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Sipariş iptal edilemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}
