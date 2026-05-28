from flask import Blueprint, request, jsonify
from configuracion.base_datos import db
from werkzeug.security import generate_password_hash, check_password_hash
import uuid
from datetime import datetime, timedelta

auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/api/auth/setup', methods=['POST'])
def setup_admin():
    datos = request.json
    # Solo permite si no hay admins
    admin = db['usuarios'].find_one({"role": "admin"})
    if admin:
        return jsonify({"error": "Ya existe un administrador en el sistema"}), 400
        
    username = datos.get("username")
    password = datos.get("password")
    
    if not username or not password:
        return jsonify({"error": "Faltan datos obligatorios"}), 400
        
    nuevo_admin = {
        "usuario_id": str(uuid.uuid4())[:8],
        "username": username,
        "password_hash": generate_password_hash(password),
        "role": "admin",
        "sucursal_id": "MATRIZ",
        "token": None
    }
    
    db['usuarios'].insert_one(nuevo_admin)
    return jsonify({"mensaje": "Administrador creado exitosamente"}), 201

@auth_bp.route('/api/auth/login', methods=['POST'])
def login():
    datos = request.json
    username = datos.get("username")
    password = datos.get("password")
    
    user = db['usuarios'].find_one({"username": username})
    if not user:
        return jsonify({"error": "Credenciales inválidas"}), 401
        
    now = datetime.utcnow()
    locked_until = user.get("locked_until")
    
    # Check if account is locked
    if locked_until and now < locked_until:
        minutos_restantes = int((locked_until - now).total_seconds() / 60) + 1
        return jsonify({"error": f"Cuenta bloqueada por seguridad. Intenta en {minutos_restantes} minutos."}), 403

    if not check_password_hash(user['password_hash'], password):
        failed_attempts = user.get("failed_attempts", 0) + 1
        update_data = {"failed_attempts": failed_attempts}
        
        if failed_attempts >= 5:
            update_data["locked_until"] = now + timedelta(minutes=15)
            db['usuarios'].update_one({"_id": user['_id']}, {"$set": update_data})
            return jsonify({"error": "Demasiados intentos fallidos. Cuenta bloqueada por 15 minutos."}), 403
            
        db['usuarios'].update_one({"_id": user['_id']}, {"$set": update_data})
        return jsonify({"error": "Credenciales inválidas"}), 401
        
    # Login exitoso
    token = uuid.uuid4().hex
    db['usuarios'].update_one({"_id": user['_id']}, {"$set": {
        "token": token,
        "failed_attempts": 0,
        "locked_until": None
    }})
    
    return jsonify({
        "mensaje": "Login exitoso",
        "token": token,
        "user": {
            "username": user["username"],
            "role": user["role"],
            "sucursal_id": user.get("sucursal_id")
        }
    }), 200

@auth_bp.route('/api/auth/me', methods=['GET'])
def get_me():
    token = request.headers.get("Authorization")
    if not token:
        return jsonify({"error": "No autorizado"}), 401
    token = token.replace("Bearer ", "")
    user = db['usuarios'].find_one({"token": token}, {"password_hash": 0, "_id": 0})
    if not user:
        return jsonify({"error": "Token inválido"}), 401
    return jsonify(user), 200
