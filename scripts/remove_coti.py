import os
import glob

base_dir = r"c:\Users\Jurni\Downloads\sistema_taller_celulares\interfaz_web"
for file_path in glob.glob(os.path.join(base_dir, "*.html")):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # We want to remove the specific lines for cotizaciones.
    # Lines to remove:
    # <a href="/cotizaciones.html" class="list-group-item list-group-item-action text-white bg-transparent border-0 py-3"><i class="fa-solid fa-file-contract me-3" style="width:20px;"></i> Cotizaciones</a>
    # <a href="/cotizaciones.html" class="list-group-item list-group-item-action text-muted bg-transparent border-0 py-2 ps-5">Cotizaciones convertidas</a>
    
    lines = content.split('\n')
    new_lines = []
    for line in lines:
        if 'href="/cotizaciones.html"' not in line:
            new_lines.append(line)
            
    with open(file_path, "w", encoding="utf-8") as f:
        f.write('\n'.join(new_lines))
        
print("Cotizaciones eliminadas de los menús.")
