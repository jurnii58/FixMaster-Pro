from flask import Blueprint, request, jsonify
from logica_negocio.gestion_cotizaciones import crear_cotizacion, listar_cotizaciones, obtener_cotizacion_por_id, marcar_convertida
from logica_negocio.gestion_reparaciones import registrar_checkin

cotizaciones_bp = Blueprint('cotizaciones_bp', __name__)


@cotizaciones_bp.route('/api/cotizaciones', methods=['GET'])
def api_listar():
    docs, status = listar_cotizaciones()
    return jsonify(docs), status


@cotizaciones_bp.route('/api/cotizaciones/nueva', methods=['POST'])
def api_crear():
    data = request.get_json()
    if not data:
        return jsonify({'error':'No data'}), 400
    respuesta, status = crear_cotizacion(data)
    return jsonify(respuesta), status


@cotizaciones_bp.route('/api/cotizaciones/<cot_id>', methods=['GET'])
def api_get(cot_id):
    doc = obtener_cotizacion_por_id(cot_id)
    if not doc:
        return jsonify({'error':'No encontrado'}), 404
    return jsonify(doc), 200


@cotizaciones_bp.route('/api/cotizaciones/convertir/<cot_id>', methods=['POST'])
def api_convertir(cot_id):
    cot = obtener_cotizacion_por_id(cot_id)
    if not cot:
        return jsonify({'error':'Cotización no encontrada'}), 404

    # Construir datos para registrar_checkin y crear ticket de reparación
    datos_reparacion = {
        'cliente': cot.get('cliente', {}),
        'equipo': cot.get('equipo', {}),
        'diagnostico_inicial': cot.get('items', []),
        'presupuesto': cot.get('presupuesto', 0.0),
        'checklist_ingreso': {}
    }
    respuesta, status = registrar_checkin(datos_reparacion)
    if status == 201:
        ticket = respuesta.get('ticket')
        ok = marcar_convertida(cot_id, ticket.get('ticket_id'))
        return jsonify({'mensaje':'Cotización convertida','ticket': ticket}), 201
    else:
        return jsonify({'error':'No se pudo crear orden a partir de cotización'}), 500
