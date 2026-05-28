from flask import Flask, send_from_directory
from flask_cors import CORS
import os

# Importar Blueprints
from rutas_api.api_inventario import inventario_bp
from rutas_api.api_ventas import ventas_bp
from rutas_api.api_reparaciones import reparaciones_bp
from rutas_api.api_dashboard import dashboard_bp
from rutas_api.api_cotizaciones import cotizaciones_bp
from rutas_api.api_clientes import clientes_bp
from rutas_api.api_reportes import reportes_bp
from rutas_api.api_calendario import calendario_bp
from rutas_api.api_config import config_bp
from rutas_api.api_ventas_pdf import ventas_pdf_bp
from rutas_api.api_auth import auth_bp
from rutas_api.api_usuarios import usuarios_bp
from rutas_api.api_sucursales import sucursales_bp
from rutas_api.api_auditoria import auditoria_bp
from rutas_api.api_respaldos import respaldos_bp

# Configurar rutas
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INTERFAZ_DIR = os.path.join(BASE_DIR, 'interfaz_web')

app = Flask(__name__, static_folder=INTERFAZ_DIR, static_url_path='')

# Habilitar CORS para permitir peticiones desde el frontend separado
CORS(app)

# Registrar Blueprints
app.register_blueprint(inventario_bp)
app.register_blueprint(ventas_bp)
app.register_blueprint(reparaciones_bp)
app.register_blueprint(dashboard_bp)
app.register_blueprint(cotizaciones_bp)
app.register_blueprint(clientes_bp)
app.register_blueprint(reportes_bp)
app.register_blueprint(calendario_bp)
app.register_blueprint(config_bp)
app.register_blueprint(ventas_pdf_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(usuarios_bp)
app.register_blueprint(sucursales_bp)
app.register_blueprint(auditoria_bp)
app.register_blueprint(respaldos_bp)

# Middleware global para inyectar request.user (y empresa_id) en todas las rutas API protegidas
from flask import request, jsonify
from configuracion.base_datos import _real_db

@app.before_request
def authenticate_and_set_tenant():
    if request.path.startswith('/api/') and not request.path.startswith('/api/auth/login') and not request.path.startswith('/api/auth/setup'):
        token = request.headers.get("Authorization")
        if token:
            token = token.replace("Bearer ", "")
            user = _real_db['usuarios'].find_one({"token": token})
            if user:
                request.user = user
            else:
                return jsonify({"error": "No autorizado (token inválido o sesión expirada)"}), 401
        else:
            return jsonify({"error": "No autorizado (falta token de autenticación)"}), 401

# Servir archivos estáticos de interfaz_web
@app.route('/')
def index():
    return send_from_directory(INTERFAZ_DIR, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(INTERFAZ_DIR, filename)

from dotenv import load_dotenv
load_dotenv()
PORT = int(os.getenv("PORT", 5001))

if __name__ == '__main__':
    # En desarrollo local, HTTP en localhost funciona como un contexto seguro para la cámara.
    # Si existen certificados en ./certs (cert.pem, key.pem), arrancar con HTTPS.
    certs_dir = os.path.join(BASE_DIR, 'certs')
    cert_file = os.path.join(certs_dir, 'cert.pem')
    key_file = os.path.join(certs_dir, 'key.pem')

    if os.path.exists(cert_file) and os.path.exists(key_file):
        print(f"Usando certificados SSL: {cert_file}, {key_file}")
        app.run(debug=True, host='0.0.0.0', port=PORT, ssl_context=(cert_file, key_file))
    else:
        print("No se encontraron certificados en ./certs — arrancando sin SSL.")
        app.run(debug=True, host='0.0.0.0', port=PORT)
