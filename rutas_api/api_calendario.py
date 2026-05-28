from flask import Blueprint, request, jsonify
from logica_negocio.gestion_calendario import crear_evento, listar_eventos, borrar_evento, upcoming_reminders

calendario_bp = Blueprint('calendario_bp', __name__)


@calendario_bp.route('/api/calendario/events', methods=['GET'])
def api_list_events():
    start = request.args.get('start')
    end = request.args.get('end')
    data, status = listar_eventos(start, end)
    return jsonify(data), status


@calendario_bp.route('/api/calendario/events', methods=['POST'])
def api_create_event():
    data = request.get_json()
    resp, status = crear_evento(data)
    return jsonify(resp), status


@calendario_bp.route('/api/calendario/events/<event_id>', methods=['DELETE'])
def api_delete_event(event_id):
    ok = borrar_evento(event_id)
    if ok:
        return jsonify({'mensaje':'Borrado'}), 200
    else:
        return jsonify({'error':'No encontrado'}), 404


@calendario_bp.route('/api/calendario/reminders/upcoming', methods=['GET'])
def api_upcoming_reminders():
    minutes = request.args.get('minutes', 60)
    data, status = upcoming_reminders(minutes)
    return jsonify(data), status
