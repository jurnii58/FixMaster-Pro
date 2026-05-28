from datetime import datetime
from flask import Blueprint, request, jsonify
from configuracion.base_datos import db
from logica_negocio.gestion_ventas import registrar_venta
from logica_negocio.utils_auth import require_auth, registrar_auditoria

ventas_bp = Blueprint('ventas_bp', __name__)

@ventas_bp.route('/api/ventas', methods=['GET'])
@require_auth
def listar_ventas():
    """
    Endpoint para obtener todas las ventas registradas.
    """
    if db is None:
        return jsonify({"error": "No hay conexión a la base de datos"}), 500

    # Filtro por sucursal
    filtro = {}
    if request.user.get('role') != 'admin':
        filtro['sucursal_id'] = request.user.get('sucursal_id', 'MATRIZ')

    ventas = list(db["ventas"].find(filtro, {"_id": 0}))
    for venta in ventas:
        fecha = venta.get("fecha")
        if isinstance(fecha, datetime):
            venta["fecha"] = fecha.isoformat() + "Z"
    return jsonify(ventas), 200

@ventas_bp.route('/api/ventas/nueva', methods=['POST'])
@require_auth
def nueva_venta():
    """
    Endpoint para registrar una nueva venta y descontar el inventario.
    """
    datos = request.get_json()
    if not datos:
        return jsonify({"error": "No se enviaron datos"}), 400
        
    datos['usuario'] = request.user['username']
    datos['sucursal_id'] = request.user.get('sucursal_id', 'MATRIZ')
        
    respuesta, status_code = registrar_venta(datos)
    
    if status_code == 201:
        registrar_auditoria(
            request.user['username'], 
            datos['sucursal_id'], 
            "Venta Registrada", 
            f"Venta ID: {respuesta['venta'].get('venta_id')} por ${respuesta['venta'].get('total')}"
        )
        
    return jsonify(respuesta), status_code
