checkAuth();

loadWaiters();
loadProducts();
loadCategories();
loadTables();

function showTab(tabName) {
    // Tüm sekmeleri gizle
    document.getElementById('waitersTab').classList.add('hidden');
    document.getElementById('productsTab').classList.add('hidden');
    document.getElementById('categoriesTab').classList.add('hidden');
    document.getElementById('tablesTab').classList.add('hidden');
    
    // Seçili sekmeyi göster
    document.getElementById(tabName + 'Tab').classList.remove('hidden');
    
    // Tab button'larını güncelle
    document.querySelectorAll('.tabs .tab').forEach(tab => {
        tab.classList.remove('tab-active');
    });
    event.target.classList.add('tab-active');
}

// GARSONLAR
async function loadWaiters() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch('/api/users/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (!response.ok) return;
        
        const waiters = await response.json();
        const list = document.getElementById('waitersList');
        list.innerHTML = '';
        
        waiters.forEach(waiter => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${waiter.full_name}</td>
                <td><span class="badge badge-primary">${waiter.pin_code}</span></td>
                <td>
                    <button class="btn btn-sm btn-error" onclick="deleteWaiter(${waiter.id})">Sil</button>
                </td>
            `;
            list.appendChild(row);
        });
    } catch (error) {
        console.error('Garsonlar yüklenemedi:', error);
    }
}

async function addWaiter() {
    const token = localStorage.getItem('token');
    const fullName = document.getElementById('waiterName').value;
    
    if (!fullName) {
        showToast('Lütfen ad soyad girin', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/users/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                full_name: fullName,
                role: 'WAITER'
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            document.getElementById('waiterName').value = '';
            document.getElementById('newWaiterModal').close();
            
            // PIN'ı göster
            document.getElementById('generatedPin').textContent = data.pin_code;
            document.getElementById('pinModal').showModal();
            
            loadWaiters();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Garson eklenemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}

async function deleteWaiter(waiterId) {
    if (!confirm('Bu garsonu silmek istediğinize emin misiniz?')) {
        return;
    }
    
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`/api/users/${waiterId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            showToast('Garson silindi', 'success');
            loadWaiters();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Garson silinemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}

// ÜRÜNLER
async function loadProducts() {
    const token = localStorage.getItem('token');
    
    try {
        const [productsRes, categoriesRes] = await Promise.all([
            fetch('/api/products/', { headers: { 'Authorization': `Bearer ${token}` } }),
            fetch('/api/categories/', { headers: { 'Authorization': `Bearer ${token}` } })
        ]);
        
        const products = await productsRes.json();
        const categories = await categoriesRes.json();
        
        const list = document.getElementById('productsList');
        list.innerHTML = '';
        
        products.forEach(product => {
            const category = categories.find(c => c.id === product.category_id);
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${product.name}</td>
                <td>${category ? category.name : 'Bilinmiyor'}</td>
                <td>${product.price.toFixed(2)} ₺</td>
                <td>${product.stock_quantity}</td>
                <td>
                    <button class="btn btn-sm btn-error" onclick="deleteProduct(${product.id})">Sil</button>
                </td>
            `;
            list.appendChild(row);
        });
        
        // Kategori select'ı güncelle
        const categorySelect = document.getElementById('productCategory');
        categorySelect.innerHTML = '';
        categories.forEach(category => {
            const option = document.createElement('option');
            option.value = category.id;
            option.textContent = category.name;
            categorySelect.appendChild(option);
        });
    } catch (error) {
        console.error('Ürünler yüklenemedi:', error);
    }
}

async function addProduct() {
    const token = localStorage.getItem('token');
    const name = document.getElementById('productName').value;
    const categoryId = document.getElementById('productCategory').value;
    const price = parseFloat(document.getElementById('productPrice').value);
    const stock = parseInt(document.getElementById('productStock').value);
    
    if (!name || !categoryId || !price) {
        showToast('Lütfen tüm alanları doldurun', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/products/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                name,
                category_id: parseInt(categoryId),
                price,
                stock_quantity: stock
            })
        });
        
        if (response.ok) {
            showToast('Ürün eklendi', 'success');
            document.getElementById('newProductModal').close();
            document.getElementById('productName').value = '';
            document.getElementById('productPrice').value = '';
            document.getElementById('productStock').value = '0';
            loadProducts();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Ürün eklenemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}

async function deleteProduct(productId) {
    if (!confirm('Bu ürünü silmek istediğinize emin misiniz?')) {
        return;
    }
    
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch(`/api/products/${productId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (response.ok) {
            showToast('Ürün silindi', 'success');
            loadProducts();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Ürün silinemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}

// KATEGORİLER
async function loadCategories() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch('/api/categories/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const categories = await response.json();
        const list = document.getElementById('categoriesList');
        list.innerHTML = '';
        
        categories.forEach(category => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${category.name}</td>
                <td>
                    <button class="btn btn-sm btn-warning" disabled>Düzenle</button>
                </td>
            `;
            list.appendChild(row);
        });
    } catch (error) {
        console.error('Kategoriler yüklenemedi:', error);
    }
}

async function addCategory() {
    const token = localStorage.getItem('token');
    const name = document.getElementById('categoryName').value;
    
    if (!name) {
        showToast('Lütfen kategori adı girin', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/categories/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ name })
        });
        
        if (response.ok) {
            showToast('Kategori eklendi', 'success');
            document.getElementById('newCategoryModal').close();
            document.getElementById('categoryName').value = '';
            loadCategories();
            loadProducts(); // Ürün listesini güncelle
        } else {
            const error = await response.json();
            showToast(error.detail || 'Kategori eklenemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}

// MASALAR
async function loadTables() {
    const token = localStorage.getItem('token');
    
    try {
        const response = await fetch('/api/tables/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        const tables = await response.json();
        const list = document.getElementById('tablesList');
        list.innerHTML = '';
        
        tables.forEach(table => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>Masa ${table.number}</td>
                <td>${table.capacity} Kişi</td>
                <td>
                    <span class="badge ${table.current_waiter_id ? 'badge-error' : 'badge-success'}">
                        ${table.current_waiter_id ? 'Dolu' : 'Boş'}
                    </span>
                </td>
            `;
            list.appendChild(row);
        });
    } catch (error) {
        console.error('Masalar yüklenemedi:', error);
    }
}

async function addTable() {
    const token = localStorage.getItem('token');
    const number = parseInt(document.getElementById('tableNumber').value);
    const capacity = parseInt(document.getElementById('tableCapacity').value);
    
    if (!number || !capacity) {
        showToast('Lütfen tüm alanları doldurun', 'error');
        return;
    }
    
    try {
        const response = await fetch('/api/tables/', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${token}`,
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ number, capacity })
        });
        
        if (response.ok) {
            showToast('Masa eklendi', 'success');
            document.getElementById('newTableModal').close();
            document.getElementById('tableNumber').value = '';
            document.getElementById('tableCapacity').value = '4';
            loadTables();
        } else {
            const error = await response.json();
            showToast(error.detail || 'Masa eklenemedi', 'error');
        }
    } catch (error) {
        showToast('Bir hata oluştu: ' + error.message, 'error');
    }
}
