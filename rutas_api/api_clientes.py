from flask import Blueprint, request, jsonify
from logica_negocio.gestion_clientes import crear_cliente, listar_clientes, obtener_cliente, obtener_historial_reparaciones, crear_garantia, listar_garantias_cliente

clientes_bp = Blueprint('clientes_bp', __name__)


@clientes_bp.route('/api/clientes', methods=['GET'])
def api_listar():
    q = request.args.get('q')
    docs, status = listar_clientes(q)
    return jsonify(docs), status


@clientes_bp.route('/api/clientes/nuevo', methods=['POST'])
def api_nuevo():
    data = request.get_json()
    resp, status = crear_cliente(data)
    return jsonify(resp), status


@clientes_bp.route('/api/clientes/<client_id>', methods=['GET'])
def api_get(client_id):
    c = obtener_cliente(client_id)
    if not c:
        return jsonify({'error':'No encontrado'}), 404
    return jsonify(c), 200


@clientes_bp.route('/api/clientes/<client_id>/historial', methods=['GET'])
def api_historial(client_id):
    c = obtener_cliente(client_id)
    if not c:
        return jsonify({'error':'Cliente no encontrado'}), 404
    reparaciones = obtener_historial_reparaciones(c)
    return jsonify({'reparaciones': reparaciones}), 200


@clientes_bp.route('/api/garantias/nueva', methods=['POST'])
def api_garantia_nueva():
    data = request.get_json()
    resp, status = crear_garantia(data)
    return jsonify(resp), status


@clientes_bp.route('/api/clientes/<client_id>/garantias', methods=['GET'])
def api_garantias_cliente(client_id):
    resp, status = listar_garantias_cliente(client_id)
    return jsonify(resp), status
