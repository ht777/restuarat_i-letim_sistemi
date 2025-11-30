// Kimlik doğrulama kontrolü
function checkAuth() {
    const token = localStorage.getItem('token');
    const role = localStorage.getItem('role');
    
    // Eğer login sayfasında değilsek ve token yoksa, login'e yönlendir
    if (!token && !window.location.pathname.includes('login.html')) {
        window.location.href = '/login.html';
        return;
    }
    
    // Eğer login sayfasında ve token varsa, dashboard'a yönlendir
    if (token && window.location.pathname.includes('login.html')) {
        if (role === 'ADMIN') {
            window.location.href = '/admin.html';
        } else {
            window.location.href = '/tables.html';
        }
        return;
    }
    
    // Sidebar'ı rol bazlı güncelle
    if (token && document.getElementById('sidebarMenu')) {
        updateSidebar(role);
    }
}

// Sidebar'ı rol bazlı güncelle
function updateSidebar(role) {
    const sidebar = document.getElementById('sidebarMenu');
    if (!sidebar) return;
    
    const adminLinks = `
        <li class="mb-4">
            <h2 class="text-2xl font-bold text-primary">🍽️ Restoran</h2>
        </li>
        <li><a href="/admin.html">📊 Dashboard</a></li>
        <li><a href="/tables.html">🪑 Masalar</a></li>
        <li><a href="/orders.html">📋 Siparişler</a></li>
        <li><a href="/reports.html">📈 Raporlar</a></li>
        <li><a href="/settings.html">⚙️ Ayarlar</a></li>
        <li><a onclick="logout()">🚪 Çıkış</a></li>
    `;
    
    const waiterLinks = `
        <li class="mb-4">
            <h2 class="text-2xl font-bold text-primary">🍽️ Restoran</h2>
        </li>
        <li><a href="/tables.html">🪑 Masalar</a></li>
        <li><a href="/orders.html">📋 Siparişler</a></li>
        <li><a onclick="logout()">🚪 Çıkış</a></li>
    `;
    
    sidebar.innerHTML = role === 'ADMIN' ? adminLinks : waiterLinks;
}

// Çıkış yap
function logout() {
    localStorage.removeItem('token');
    localStorage.removeItem('role');
    window.location.href = '/login.html';
}

// Toast bildirimi
function showToast(message, type = 'info') {
    alert(message);
}
