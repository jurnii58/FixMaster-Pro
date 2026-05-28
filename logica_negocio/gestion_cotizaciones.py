from configuracion.base_datos import db
from datetime import datetime
import uuid

def crear_cotizacion(datos):
    if db is None:
        return {"error": "No hay conexión a la base de datos"}, 500

    cliente = datos.get('cliente', {})
    equipo = datos.get('equipo', {})
    items = datos.get('items', [])
    presupuesto = float(datos.get('presupuesto', 0.0))

    cotizacion_id = f"Q-{str(uuid.uuid4())[:8].upper()}"
    nueva = {
        'cotizacion_id': cotizacion_id,
        'fecha': datetime.utcnow(),
        'cliente': cliente,
        'equipo': equipo,
        'items': items,
        'presupuesto': presupuesto,
        'estado': 'Pendiente',
        'converted_to': None
    }
    db['cotizaciones'].insert_one(nueva)
    if '_id' in nueva:
        del nueva['_id']
    return {'mensaje':'Cotización creada','cotizacion': nueva}, 201

def listar_cotizaciones():
    if db is None:
        return {'error':'No hay conexión'}, 500
    docs = list(db['cotizaciones'].find({}, {'_id':0}))
    return docs, 200

def obtener_cotizacion_por_id(cid):
    if db is None:
        return None
    return db['cotizaciones'].find_one({'cotizacion_id': cid}, {'_id':0})

def marcar_convertida(cid, ticket_id):
    if db is None:
        return False
    res = db['cotizaciones'].update_one({'cotizacion_id': cid}, {'$set': {'estado':'Convertida', 'converted_to': ticket_id}})
    return res.modified_count > 0
