// Check if logged in, otherwise redirect immediately
if (!localStorage.getItem('fixmaster_token') && !window.location.pathname.includes('/login.html')) {
    window.location.href = '/login.html';
}

// Sobreescribir fetch para enviar siempre el token
const originalFetch = window.fetch;
window.fetch = async function() {
    let [resource, config] = arguments;
    if(!config) config = {};
    if(!config.headers) config.headers = {};
    
    // Si no es un FormData (que no requiere Content-Type json)
    if(!(config.body instanceof FormData)) {
        if(!config.headers['Content-Type'] && !config.headers['content-type']) {
            config.headers['Content-Type'] = 'application/json';
        }
    }

    const token = localStorage.getItem('fixmaster_token');
    if(token) {
        config.headers['Authorization'] = 'Bearer ' + token;
    }
    
    const response = await originalFetch(resource, config);
    
    if(response.status === 401) {
        // Redirigir al login si el token expira o es inválido
        localStorage.removeItem('fixmaster_token');
        localStorage.removeItem('fixmaster_user');
        window.location.href = '/login.html';
    }
    
    return response;
};

document.addEventListener('DOMContentLoaded', () => {
    const user = JSON.parse(localStorage.getItem('fixmaster_user') || '{}');
    if (user.role && user.role !== 'admin') {
        // Hide configuration links
        document.querySelectorAll('a[href="/configuracion.html"]').forEach(el => {
            el.style.display = 'none';
        });
        
        // If already on configuracion.html, redirect
        if (window.location.pathname.includes('/configuracion.html')) {
            alert('Acceso denegado: Esta área es exclusiva para el Administrador.');
            window.location.href = '/';
        }
    }
    
    // Configuración del Tema (Claro/Oscuro)
    const toggleThemeBtn = document.getElementById('theme-toggle');
    const currentTheme = localStorage.getItem('fixmaster_theme') || 'dark';
    if(currentTheme === 'light') {
        document.documentElement.setAttribute('data-theme', 'light');
        if(toggleThemeBtn) toggleThemeBtn.innerHTML = '<i class="fa-solid fa-moon text-dark"></i>';
    }
    
    if(toggleThemeBtn) {
        toggleThemeBtn.addEventListener('click', () => {
            const current = document.documentElement.getAttribute('data-theme');
            if(current === 'light') {
                document.documentElement.removeAttribute('data-theme');
                localStorage.setItem('fixmaster_theme', 'dark');
                toggleThemeBtn.innerHTML = '<i class="fa-solid fa-sun text-white"></i>';
            } else {
                document.documentElement.setAttribute('data-theme', 'light');
                localStorage.setItem('fixmaster_theme', 'light');
                toggleThemeBtn.innerHTML = '<i class="fa-solid fa-moon text-dark"></i>';
            }
        });
    }
});

// Global Notifications System
document.addEventListener('DOMContentLoaded', () => {
  const bellIcon = document.querySelector('.fa-bell');
  if (!bellIcon || window.location.pathname.includes('login.html')) return;
  
  // Wrap bell in dropdown if not already wrapped
  if (!document.getElementById('alertas-dropdown')) {
      const wrapper = document.createElement('div');
      wrapper.className = 'dropdown';
      
      // Insert wrapper before bell and move bell inside wrapper
      bellIcon.parentElement.insertBefore(wrapper, bellIcon);
      wrapper.appendChild(bellIcon);
      
      // Update bell icon styling
      bellIcon.style.color = 'var(--text-main)';
      bellIcon.className = 'fa-regular fa-bell';
      
      wrapper.innerHTML = `
        <button class="btn btn-link p-0 position-relative" type="button" data-bs-toggle="dropdown" aria-expanded="false" style="text-decoration: none;">
          <i class="fa-regular fa-bell" style="font-size: 1.2rem; color: var(--text-main);"></i>
          <span class="position-absolute top-0 start-100 translate-middle badge rounded-pill bg-danger" style="font-size: 0.55rem; display:none;" id="bell-badge">0</span>
        </button>
        <ul class="dropdown-menu dropdown-menu-end shadow border-0" style="background: var(--bg-card); min-width: 320px;" id="alertas-dropdown">
          <li><h6 class="dropdown-header text-muted">Cargando notificaciones...</h6></li>
        </ul>
      `;
      // Hide invasive #alertas div if it exists on index.html
      const oldAlerts = document.getElementById('alertas');
      if (oldAlerts) oldAlerts.style.display = 'none';
  }

  // Fetch notifications globally
  const token = localStorage.getItem('fixmaster_token');
  if (!token) return;
  
  fetch('/api/dashboard/summary?sucursal=GLOBAL', {
      headers: { 'Authorization': `Bearer ${token}` }
  })
  .then(r => r.json())
  .then(data => {
      const dropdown = document.getElementById('alertas-dropdown');
      const badge = document.getElementById('bell-badge');
      if (!dropdown || !badge) return;
      
      dropdown.innerHTML = '<li><h6 class="dropdown-header text-muted">Notificaciones</h6></li>';
      let count = 0;
      
      if (data.stock_alerts && data.stock_alerts.length) {
        data.stock_alerts.slice(0,5).forEach(s => {
          count++;
          dropdown.innerHTML += `<li><a class="dropdown-item py-2" href="/inventario.html" style="color: var(--neon-pink);"><i class="fa-solid fa-triangle-exclamation me-2"></i> Stock Bajo: ${s.nombre} (${s.stock})</a></li>`;
        });
      }
      
      if (data.long_waiting_reparaciones && data.long_waiting_reparaciones.length) {
        count++;
        dropdown.innerHTML += `<li><a class="dropdown-item py-2" href="/reparaciones.html" style="color: #ffaa00;"><i class="fa-solid fa-clock me-2"></i> Ordenes demoradas (>7 dias): ${data.long_waiting_reparaciones.length}</a></li>`;
      }

      if (count === 0) {
        dropdown.innerHTML += `<li><div class="dropdown-item text-center text-muted small py-2">Sin notificaciones nuevas</div></li>`;
        badge.style.display = 'none';
      } else {
        badge.style.display = 'block';
        badge.innerText = count;
      }
      
      // Hide the notifications badge when dropdown is clicked so it "dismisses" the unread state visually
      wrapper = badge.closest('.dropdown');
      if(wrapper) {
         wrapper.addEventListener('shown.bs.dropdown', () => {
            badge.style.display = 'none';
         });
      }
  }).catch(e => console.error("Error fetching notifications", e));
});

// Función global para cerrar sesión
window.cerrarSesion = function() {
    localStorage.removeItem('fixmaster_token');
    localStorage.removeItem('fixmaster_user');
    window.location.href = '/login.html';
};
