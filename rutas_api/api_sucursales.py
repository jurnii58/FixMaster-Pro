from flask import Blueprint, request, jsonify
from configuracion.base_datos import db
from logica_negocio.utils_auth import require_admin
import uuid

sucursales_bp = Blueprint('sucursales_bp', __name__)

@sucursales_bp.route('/api/sucursales', methods=['GET'])
def get_sucursales():
    sucs = list(db['sucursales'].find({}, {"_id": 0}))
    # Si está vacío, por defecto devolvemos la MATRIZ para que el sistema funcione
    if not sucs:
        db['sucursales'].insert_one({"sucursal_id": "MATRIZ", "nombre": "Matriz Principal"})
        sucs = [{"sucursal_id": "MATRIZ", "nombre": "Matriz Principal"}]
    return jsonify(sucs), 200

@sucursales_bp.route('/api/sucursales', methods=['POST'])
@require_admin
def add_sucursal():
    datos = request.json
    nombre = datos.get("nombre")
    if not nombre:
        return jsonify({"error": "Nombre es requerido"}), 400
        
    sucursal_id = nombre.upper().replace(" ", "_")[:15]
    if db['sucursales'].find_one({"sucursal_id": sucursal_id}):
        return jsonify({"error": "La sucursal ya existe"}), 400
        
    db['sucursales'].insert_one({
        "sucursal_id": sucursal_id,
        "nombre": nombre,
        "direccion": datos.get("direccion", "")
    })
    
    return jsonify({"mensaje": "Sucursal creada", "sucursal_id": sucursal_id}), 201
