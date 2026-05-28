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

// Función global para cerrar sesión
window.cerrarSesion = function() {
    localStorage.removeItem('fixmaster_token');
    localStorage.removeItem('fixmaster_user');
    window.location.href = '/login.html';
};
