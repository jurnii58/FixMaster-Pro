from flask import Blueprint, jsonify, send_file
from configuracion.base_datos import db
from logica_negocio.utils_auth import require_admin
import json
from bson import json_util
import zipfile
import io
import os
from datetime import datetime

respaldos_bp = Blueprint('respaldos_bp', __name__)

@respaldos_bp.route('/api/respaldos/descargar', methods=['GET'])
@require_admin
def descargar_respaldo():
    if db is None:
        return jsonify({"error": "No hay conexión a la base de datos"}), 500
        
    try:
        # Create an in-memory zip file
        memory_file = io.BytesIO()
        with zipfile.ZipFile(memory_file, 'w', zipfile.ZIP_DEFLATED) as zf:
            colecciones = db.list_collection_names()
            for coll_name in colecciones:
                # Fetch all documents in the collection
                documentos = list(db[coll_name].find({}))
                # Convert to JSON string using bson.json_util to handle ObjectIds and dates correctly
                json_data = json.loads(json_util.dumps(documentos))
                json_str = json.dumps(json_data, indent=4, ensure_ascii=False)
                
                # Write to zip
                zf.writestr(f"{coll_name}.json", json_str.encode('utf-8'))
                
        # Prepare the zip file for download
        memory_file.seek(0)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"Respaldo_FixMaster_{timestamp}.zip"
        
        return send_file(
            memory_file,
            mimetype='application/zip',
            as_attachment=True,
            download_name=filename
        )
    except Exception as e:
        return jsonify({"error": f"Error generando respaldo: {str(e)}"}), 500
