from flask import Blueprint, request, jsonify
from configuracion.base_datos import db
from werkzeug.security import generate_password_hash
import uuid

usuarios_bp = Blueprint('usuarios_bp', __name__)

def verify_admin(token):
    if not token: return False
    token = token.replace("Bearer ", "")
    user = db['usuarios'].find_one({"token": token, "role": "admin"})
    return user is not None

@usuarios_bp.route('/api/usuarios', methods=['GET', 'POST'])
def manage_usuarios():
    token = request.headers.get("Authorization")
    if not verify_admin(token):
        return jsonify({"error": "No autorizado, requiere privilegios de administrador"}), 403
        
    if request.method == 'GET':
        users = list(db['usuarios'].find({}, {"password_hash": 0, "_id": 0}))
        return jsonify(users), 200
        
    if request.method == 'POST':
        datos = request.json
        username = datos.get("username")
        password = datos.get("password")
        role = datos.get("role", "user")
        sucursal_id = datos.get("sucursal_id", "MATRIZ")
        
        if db['usuarios'].find_one({"username": username}):
            return jsonify({"error": "El nombre de usuario ya está en uso"}), 400
            
        nuevo_user = {
            "usuario_id": str(uuid.uuid4())[:8],
            "username": username,
            "password_hash": generate_password_hash(password),
            "role": role,
            "sucursal_id": sucursal_id,
            "token": None
        }
        db['usuarios'].insert_one(nuevo_user)
        return jsonify({"mensaje": "Usuario creado exitosamente"}), 201

@usuarios_bp.route('/api/usuarios/<user_id>', methods=['DELETE'])
def delete_usuario(user_id):
    token = request.headers.get("Authorization")
    if not verify_admin(token):
        return jsonify({"error": "No autorizado"}), 403
        
    res = db['usuarios'].delete_one({"usuario_id": user_id})
    if res.deleted_count > 0:
        return jsonify({"mensaje": "Usuario eliminado"}), 200
    return jsonify({"error": "Usuario no encontrado"}), 404
