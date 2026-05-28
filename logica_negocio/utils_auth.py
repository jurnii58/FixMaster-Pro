from functools import wraps
from flask import request, jsonify
from configuracion.base_datos import db
from datetime import datetime

def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            # Si no hay token, mock para desarrollo local o rechazar
            # Por seguridad, devolver 401
            return jsonify({"error": "No autorizado, falta token"}), 401
            
        token = token.replace("Bearer ", "")
        user = db['usuarios'].find_one({"token": token})
        if not user:
            return jsonify({"error": "Token inválido"}), 401
            
        request.user = user
        return f(*args, **kwargs)
    return decorated

def require_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get("Authorization")
        if not token:
            return jsonify({"error": "No autorizado, falta token"}), 401
            
        token = token.replace("Bearer ", "")
        user = db['usuarios'].find_one({"token": token})
        if not user or user.get("role") != "admin":
            return jsonify({"error": "Privilegios de administrador requeridos"}), 403
            
        request.user = user
        return f(*args, **kwargs)
    return decorated

def registrar_auditoria(usuario_nombre, sucursal_id, accion, detalle):
    """
    Registra un evento en el log de auditoría
    """
    if db is not None:
        db['auditoria'].insert_one({
            "fecha": datetime.utcnow(),
            "usuario": usuario_nombre,
            "sucursal_id": sucursal_id,
            "accion": accion,
            "detalle": detalle
        })
