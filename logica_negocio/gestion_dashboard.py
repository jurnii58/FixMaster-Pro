from configuracion.base_datos import db
from datetime import datetime, timedelta

def get_summary(stock_threshold=3, long_wait_days=7, sucursal_id=None):
    if db is None:
        return {"error": "No hay conexión a la base de datos"}, 500

    now = datetime.utcnow()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    
    filtro_general = {}
    if sucursal_id and sucursal_id != "GLOBAL":
        filtro_general["sucursal_id"] = sucursal_id

    # Ventas del día
    filtro_ventas = {"fecha": {"$gte": today_start}}
    filtro_ventas.update(filtro_general)
    ventas_today = list(db["ventas"].find(filtro_ventas, {"_id": 0}))
    ventas_count = len(ventas_today)
    ventas_total = sum(v.get("total", 0) for v in ventas_today)

    # Reparaciones del día
    filtro_reparaciones = {"fecha_entrada": {"$gte": today_start}}
    filtro_reparaciones.update(filtro_general)
    reparaciones_today_count = db["reparaciones"].count_documents(filtro_reparaciones)

    # Reparaciones listas para entrega
    filtro_ready = {"estado": {"$in": ["Terminado", "Listo para entrega", "Listo"]}}
    filtro_ready.update(filtro_general)
    reparaciones_ready = list(db["reparaciones"].find(filtro_ready, {"_id":0, "ticket_id":1, "cliente":1, "equipo":1, "fecha_entrada":1, "estado":1}))

    # Alertas de stock bajo
    if sucursal_id and sucursal_id != "GLOBAL":
        # Check specific branch stock using dot notation
        filtro_stock = {f"stock_sucursales.{sucursal_id}": {"$lte": stock_threshold, "$exists": True}}
    else:
        filtro_stock = {"stock": {"$lte": stock_threshold}}
        
    stock_alerts_raw = list(db["inventario"].find(filtro_stock, {"_id":0, "codigo_barras":1, "nombre":1, "stock":1, "stock_sucursales":1}))
    
    stock_alerts = []
    for item in stock_alerts_raw:
        s_qty = item.get("stock_sucursales", {}).get(sucursal_id, item.get("stock", 0)) if sucursal_id and sucursal_id != "GLOBAL" else item.get("stock", 0)
        stock_alerts.append({
            "codigo_barras": item.get("codigo_barras"),
            "nombre": item.get("nombre"),
            "stock": s_qty
        })

    # Reparaciones con mucho tiempo en taller
    cutoff = now - timedelta(days=long_wait_days)
    filtro_long_waiting = {"fecha_entrada": {"$lte": cutoff}, "estado": {"$nin": ["Terminado", "Listo para entrega", "Listo"]}}
    filtro_long_waiting.update(filtro_general)
    long_waiting = list(db["reparaciones"].find(filtro_long_waiting, {"_id":0, "ticket_id":1, "cliente":1, "equipo":1, "fecha_entrada":1, "estado":1}))

    summary = {
        "ventas_count": ventas_count,
        "ventas_total": ventas_total,
        "reparaciones_today_count": reparaciones_today_count,
        "reparaciones_ready": reparaciones_ready,
        "stock_alerts": stock_alerts,
        "long_waiting_reparaciones": long_waiting
    }

    return summary, 200
