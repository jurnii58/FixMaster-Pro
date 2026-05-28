import os
import glob

html_files = glob.glob('interfaz_web/*.html')

pwa_head_content = """
<!-- PWA Meta Tags -->
<link rel="manifest" href="/manifest.json">
<meta name="theme-color" content="#050505">
<link rel="apple-touch-icon" href="https://cdn-icons-png.flaticon.com/512/3233/3233483.png">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
"""

pwa_body_content = """
<!-- PWA Service Worker -->
<script>
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker.register('/sw.js')
        .then(reg => console.log('SW registrado', reg.scope))
        .catch(err => console.log('SW falló', err));
    });
  }
</script>
"""

for filepath in html_files:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
        
    updated = False
    
    if '<link rel="manifest"' not in content and '</head>' in content:
        content = content.replace('</head>', pwa_head_content + '\n</head>')
        updated = True
        
    if '/sw.js' not in content and '</body>' in content:
        content = content.replace('</body>', pwa_body_content + '\n</body>')
        updated = True
        
    if updated:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Inyectado PWA en {filepath}")
    else:
        print(f"Saltado {filepath} (ya contiene PWA)")
