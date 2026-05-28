from configuracion.base_datos import db
from datetime import datetime, timedelta
from bson.objectid import ObjectId


def crear_evento(data):
    if db is None:
        return {'error':'No hay conexión'}, 500
    title = data.get('title')
    date = data.get('date')  # ISO date string
    time = data.get('time')  # optional HH:MM
    reminder_minutes = int(data.get('reminder_minutes', 0))
    if not title or not date:
        return {'error':'title y date son requeridos'}, 400
    try:
        dt = datetime.fromisoformat(date + ('T' + time if time else ''))
    except Exception:
        try:
            dt = datetime.fromisoformat(date)
        except Exception:
            return {'error':'Formato de fecha inválido'}, 400

    evento = {
        'title': title,
        'datetime': dt,
        'reminder_minutes': reminder_minutes,
        'created_at': datetime.utcnow(),
        'notes': data.get('notes','')
    }
    res = db['calendario'].insert_one(evento)
    evento['id'] = str(res.inserted_id)
    # don't return _id field
    return {'mensaje':'Evento creado','evento': {'id': evento['id'], 'title': evento['title'], 'datetime': evento['datetime'].isoformat(), 'reminder_minutes': evento['reminder_minutes'], 'notes': evento['notes']}}, 201


def listar_eventos(start_iso=None, end_iso=None):
    if db is None:
        return [], 500
    query = {}
    if start_iso:
        try:
            start = datetime.fromisoformat(start_iso)
            query['datetime'] = {'$gte': start}
        except Exception:
            pass
    if end_iso:
        try:
            end = datetime.fromisoformat(end_iso)
            if 'datetime' in query:
                query['datetime']['$lt'] = end
            else:
                query['datetime'] = {'$lt': end}
        except Exception:
            pass
    docs = list(db['calendario'].find(query))
    out = []
    for d in docs:
        out.append({'id': str(d.get('_id')), 'title': d.get('title'), 'datetime': d.get('datetime').isoformat(), 'reminder_minutes': d.get('reminder_minutes',0), 'notes': d.get('notes','')})
    return out, 200


def borrar_evento(event_id):
    if db is None:
        return False
    try:
        res = db['calendario'].delete_one({'_id': ObjectId(event_id)})
        return res.deleted_count > 0
    except Exception:
        return False


def upcoming_reminders(within_minutes=60):
    if db is None:
        return [], 500
    now = datetime.utcnow()
    cutoff = now + timedelta(minutes=int(within_minutes))
    docs = list(db['calendario'].find({'datetime': {'$gte': now, '$lte': cutoff}}))
    out = []
    for d in docs:
        out.append({'id': str(d.get('_id')), 'title': d.get('title'), 'datetime': d.get('datetime').isoformat(), 'reminder_minutes': d.get('reminder_minutes',0)})
    return out, 200
