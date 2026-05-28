from flask import Blueprint, jsonify, request
from configuracion.base_datos import db
from logica_negocio.utils_auth import require_admin

auditoria_bp = Blueprint('auditoria_bp', __name__)

@auditoria_bp.route('/api/auditoria', methods=['GET'])
@require_admin
def get_auditoria():
    limit = int(request.args.get('limit', 100))
    logs = list(db['auditoria'].find({}, {"_id": 0}).sort("fecha", -1).limit(limit))
    return jsonify(logs), 200
