from configuracion.base_datos import db
from datetime import datetime, timedelta

def corte_de_caja(fecha_str=None, rango='dia', sucursal_id=None):
    if db is None:
        return {'error':'No hay conexión a la base de datos'}, 500

    if fecha_str:
        try:
            fecha = datetime.fromisoformat(fecha_str)
        except Exception:
            fecha = datetime.utcnow()
    else:
        fecha = datetime.utcnow()

    start = fecha.replace(hour=0, minute=0, second=0, microsecond=0)
    
    if rango == 'semana':
        start = start - timedelta(days=6)
        end = fecha.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
    elif rango == 'mes':
        start = start.replace(day=1)
        if start.month == 12:
            end = start.replace(year=start.year+1, month=1)
        else:
            end = start.replace(month=start.month+1)
    else:
        end = start + timedelta(days=1)

    filtro_ventas = {'fecha': {'$gte': start, '$lt': end}}
    filtro_reparaciones = {'fecha_entrada': {'$gte': start, '$lt': end}}
    
    if sucursal_id:
        filtro_ventas['sucursal_id'] = sucursal_id
        filtro_reparaciones['sucursal_id'] = sucursal_id

    # Ventas del día
    ventas = list(db['ventas'].find(filtro_ventas, {'_id':0}))
    ventas_count = len(ventas)
    ventas_total = sum(v.get('total',0) for v in ventas)

    # Desglosar por método de pago
    pagos = {}
    for v in ventas:
        metodo = v.get('payment',{}).get('method') or 'Desconocido'
        pagos[metodo] = pagos.get(metodo, 0) + v.get('total',0)

    # Ingresos por reparaciones (presupuestos aceptados o trabajos terminados)
    reparaciones = list(db['reparaciones'].find(filtro_reparaciones, {'_id':0}))
    reparaciones_count = len(reparaciones)
    reparaciones_presupuesto = sum(r.get('presupuesto',0) for r in reparaciones)

    summary = {
        'fecha': start.isoformat(),
        'ventas_count': ventas_count,
        'ventas_total': ventas_total,
        'pagos': pagos,
        'reparaciones_count': reparaciones_count,
        'reparaciones_presupuesto': reparaciones_presupuesto
    }
    return summary, 200

def top_modelos(limit=10):
    if db is None:
        return [], 500
    pipeline = [
        {'$group': {'_id': '$equipo.descripcion', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': int(limit)}
    ]
    res = list(db['reparaciones'].aggregate(pipeline))
    return [{'modelo': r['_id'] or 'Desconocido', 'count': r['count']} for r in res], 200

def fallas_comunes(limit=10):
    if db is None:
        return [], 500
    pipeline = [
        {'$unwind': {'path': '$diagnostico_inicial', 'preserveNullAndEmptyArrays': True}},
        {'$group': {'_id': '$diagnostico_inicial', 'count': {'$sum': 1}}},
        {'$sort': {'count': -1}},
        {'$limit': int(limit)}
    ]
    res = list(db['reparaciones'].aggregate(pipeline))
    return [{'falla': r['_id'] or 'Sin diagnóstico', 'count': r['count']} for r in res], 200
