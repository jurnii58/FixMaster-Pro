from configuracion.base_datos import db
from datetime import datetime, timedelta
import uuid

def crear_cliente(datos):
    if db is None:
        return {"error": "No hay conexión a la base de datos"}, 500
    nombre = datos.get('nombre')
    telefono = datos.get('telefono')
    email = datos.get('email')
    direccion = datos.get('direccion')
    if not nombre:
        return {'error':'Nombre requerido'}, 400
    client_id = f"C-{str(uuid.uuid4())[:8].upper()}"
    cliente = {
        'client_id': client_id,
        'nombre': nombre,
        'telefono': telefono,
        'email': email,
        'direccion': direccion,
        'created_at': datetime.utcnow()
    }
    db['clientes'].insert_one(cliente)
    if '_id' in cliente:
        del cliente['_id']
    return {'mensaje':'Cliente creado','cliente':cliente}, 201

def listar_clientes(q=None):
    if db is None:
        return [], 500
    if q:
        regex = {'$regex': q, '$options': 'i'}
        docs = list(db['clientes'].find({'$or':[{'nombre':regex},{'telefono':regex}]},{'_id':0}))
    else:
        docs = list(db['clientes'].find({}, {'_id':0}))
    return docs, 200

def obtener_cliente(client_id):
    if db is None:
        return None
    return db['clientes'].find_one({'client_id': client_id}, {'_id':0})

def obtener_historial_reparaciones(cliente):
    # cliente is dict with nombre and telefono
    if db is None:
        return []
    query = {'$or': []}
    if cliente.get('telefono'):
        query['$or'].append({'cliente.telefono': cliente.get('telefono')})
    if cliente.get('nombre'):
        query['$or'].append({'cliente.nombre': cliente.get('nombre')})
    if not query['$or']:
        return []
    reparaciones = list(db['reparaciones'].find(query, {'_id':0}))
    return reparaciones

def crear_garantia(datos):
    if db is None:
        return {'error':'No hay conexión'}, 500
    cliente_id = datos.get('client_id')
    ticket_id = datos.get('ticket_id')
    pieza = datos.get('pieza')
    warranty_days = int(datos.get('warranty_days', 0))
    fecha_instalacion = datos.get('fecha_instalacion')
    if fecha_instalacion:
        try:
            fecha_instal = datetime.fromisoformat(fecha_instalacion)
        except Exception:
            fecha_instal = datetime.utcnow()
    else:
        fecha_instal = datetime.utcnow()
    registro = {
        'client_id': cliente_id,
        'ticket_id': ticket_id,
        'pieza': pieza,
        'fecha_instalacion': fecha_instal,
        'warranty_days': warranty_days
    }
    db['garantias'].insert_one(registro)
    if '_id' in registro:
        del registro['_id']
    return {'mensaje':'Garantía creada','garantia':registro}, 201

def listar_garantias_cliente(client_id):
    if db is None:
        return [], 500
    docs = list(db['garantias'].find({'client_id': client_id},{'_id':0}))
    out = []
    for g in docs:
        fecha = g.get('fecha_instalacion')
        if isinstance(fecha, str):
            try:
                fecha = datetime.fromisoformat(fecha)
            except Exception:
                fecha = datetime.utcnow()
        expires = fecha + timedelta(days=int(g.get('warranty_days',0)))
        out.append({**g, 'expires_at': expires.isoformat(), 'active': expires >= datetime.utcnow()})
    return out, 200
