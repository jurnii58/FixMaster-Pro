from flask import Blueprint, jsonify, request
from logica_negocio.gestion_dashboard import get_summary
from logica_negocio.utils_auth import require_auth

dashboard_bp = Blueprint('dashboard_bp', __name__)

@dashboard_bp.route('/api/dashboard/summary', methods=['GET'])
@require_auth
def dashboard_summary():
    # Admin can filter by sucursal
    sucursal_id = request.args.get('sucursal')
    # If not admin, force their own sucursal
    if request.user.get('role') != 'admin':
        sucursal_id = request.user.get('sucursal_id', 'MATRIZ')
        
    resumen, status = get_summary(sucursal_id=sucursal_id)
    return jsonify(resumen), status
