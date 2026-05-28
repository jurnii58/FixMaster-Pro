from flask import Blueprint, request, jsonify
from configuracion.base_datos import db
from werkzeug.security import generate_password_hash
from datetime import datetime
import uuid

config_bp = Blueprint('config_bp', __name__)


@config_bp.route('/api/config', methods=['GET'])
def get_config():
    doc = db['config'].find_one({'key': 'taller'}, {'_id':0})
    if not doc:
        return jsonify({'nombre':'Mi Taller','direccion':'','telefono':'','logo':None}), 200
    return jsonify(doc.get('value', {})), 200


@config_bp.route('/api/config', methods=['PUT'])
def put_config():
    data = request.get_json()
    if not data:
        return jsonify({'error':'No data'}), 400
    db['config'].update_one({'key':'taller'},{'$set':{'value':data}},{'upsert':True})
    return jsonify({'mensaje':'Configuración actualizada'}), 200


@config_bp.route('/api/empleados', methods=['GET'])
def listar_empleados():
    docs = list(db['empleados'].find({}, {'_id':0, 'password':0}))
    return jsonify(docs), 200


@config_bp.route('/api/empleados/nuevo', methods=['POST'])
def crear_empleado():
    data = request.get_json()
    required = ['nombre','role','email','password']
    if not data or not all(k in data for k in required):
        return jsonify({'error':'Faltan campos'}), 400
    if db['empleados'].find_one({'email': data['email']}):
        return jsonify({'error':'Email ya registrado'}), 400
    empleado = {
        'employee_id': f"E-{str(uuid.uuid4())[:8].upper()}",
        'nombre': data['nombre'],
        'role': data['role'],
        'email': data['email'],
        'active': True,
        'created_at': datetime.utcnow(),
        'password': generate_password_hash(data['password'])
    }
    db['empleados'].insert_one(empleado)
    empleado_clean = {k:v for k,v in empleado.items() if k!='password'}
    return jsonify({'mensaje':'Empleado creado','empleado': empleado_clean}), 201


@config_bp.route('/api/empleados/<employee_id>', methods=['PUT'])
def actualizar_empleado(employee_id):
    data = request.get_json()
    if not data:
        return jsonify({'error':'No data'}), 400
    update = {}
    for f in ['nombre','role','email','active']:
        if f in data:
            update[f] = data[f]
    if 'password' in data:
        update['password'] = generate_password_hash(data['password'])
    res = db['empleados'].update_one({'employee_id': employee_id}, {'$set': update})
    if res.matched_count == 0:
        return jsonify({'error':'No encontrado'}), 404
    return jsonify({'mensaje':'Actualizado'}), 200


@config_bp.route('/api/empleados/<employee_id>', methods=['DELETE'])
def borrar_empleado(employee_id):
    res = db['empleados'].delete_one({'employee_id': employee_id})
    if res.deleted_count == 0:
        return jsonify({'error':'No encontrado'}), 404
    return jsonify({'mensaje':'Eliminado'}), 200
