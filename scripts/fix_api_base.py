import os
import glob

base = r'c:\Users\Jurni\Downloads\sistema_taller_celulares\interfaz_web'
for f in glob.glob(os.path.join(base, '*.html')):
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    if "'http://localhost:5001/api'" in content:
        content = content.replace("'http://localhost:5001/api'", "'/api'")
        with open(f, 'w', encoding='utf-8') as file:
            file.write(content)
print("Updated API_BASE in all HTML files!")
