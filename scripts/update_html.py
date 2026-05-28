import os
import glob

base = r'c:\Users\Jurni\Downloads\sistema_taller_celulares\interfaz_web'
for f in glob.glob(os.path.join(base, '*.html')):
    if 'login.html' in f:
        continue
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    if '<script src="/auth_fetch.js"></script>' not in content:
        content = content.replace('</head>', '<script src="/auth_fetch.js"></script>\n</head>')
        with open(f, 'w', encoding='utf-8') as file:
            file.write(content)
print("Updated all HTML files!")
