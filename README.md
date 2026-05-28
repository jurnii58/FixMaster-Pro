# Sistema Taller Celulares

Instrucciones para poner en marcha y ejecutar pruebas locales.

Requisitos
- Python 3.11+
- MongoDB Atlas o local

Instalación
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

Variables de configuración
- Edita `configuracion/base_datos.py` y coloca `MONGO_URI` (puede ser Atlas). Si `db` es None, varias rutas devolverán error.

Ejecutar servidor
```powershell
python servidor_taller.py
```
- El servidor arranca en `http://0.0.0.0:5001` (o HTTPS si existen `./certs/cert.pem` y `./certs/key.pem`).

Pruebas locales (smoke tests)
- Una vez el servidor esté arriba, ejecuta:
```powershell
python scripts/run_local_tests.py
```
- El script comprobará endpoints principales: `/api/config`, `/api/empleados`, `/api/inventario`, `/api/ventas` y `/api/reparaciones/checkin`.

Notas
- Para PDFs la generación es a demanda. Los archivos no se guardan por defecto.
- Si necesitas que guarde PDFs o cree usuarios admin inicial, indícalo.
