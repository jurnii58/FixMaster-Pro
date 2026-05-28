import os
import glob

# Buscar todos los html en interfaz_web
html_files = glob.glob('interfaz_web/*.html')

LOGOUT_BTN = '<a href="#" onclick="cerrarSesion()" class="list-group-item list-group-item-action text-danger bg-transparent border-0 py-3 mt-4"><i class="fa-solid fa-right-from-bracket me-3" style="width:20px;"></i> Cerrar Sesión</a>\n    </div>\n  </div>'
THEME_TOGGLE = '<div class="d-flex align-items-center gap-2">\n      <button id="theme-toggle" class="btn btn-link text-white"><i class="fa-solid fa-sun"></i></button>\n      <i class="fa-regular fa-bell text-muted" style="font-size: 1.2rem;"></i>\n    </div>'

for filepath in html_files:
    if filepath.endswith('login.html'): continue
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    updated = False
    
    # Inyectar botón de Cerrar Sesión si no existe
    if 'Cerrar Sesión</a>' not in content:
        target = '<a href="/escaner_mostrador.html" class="list-group-item list-group-item-action text-white bg-transparent border-0 py-3"><i class="fa-solid fa-barcode me-3" style="width:20px;"></i> Buscar codigo</a>\n    </div>'
        replacement = '<a href="/escaner_mostrador.html" class="list-group-item list-group-item-action text-white bg-transparent border-0 py-3"><i class="fa-solid fa-barcode me-3" style="width:20px;"></i> Buscar codigo</a>\n      ' + LOGOUT_BTN.replace('\n    </div>\n  </div>', '\n    </div>')
        if target in content:
            content = content.replace(target, replacement)
            updated = True
            
    # Inyectar el botón del sol/luna reemplazando la campana
    if '<i class="fa-regular fa-bell text-white"' in content and 'theme-toggle' not in content:
        content = content.replace('<i class="fa-regular fa-bell text-white" style="font-size: 1.2rem;"></i>', THEME_TOGGLE)
        updated = True
    elif '<i class="fa-regular fa-bell text-muted"' in content and 'theme-toggle' not in content:
        content = content.replace('<i class="fa-regular fa-bell text-muted" style="font-size: 1.2rem;"></i>', THEME_TOGGLE)
        updated = True
        
    if updated:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"UI actualizada en {filepath}")
    else:
        print(f"Saltado {filepath}")
