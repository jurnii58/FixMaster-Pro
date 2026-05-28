from configuracion.base_datos import db
from datetime import datetime
import uuid

def registrar_venta(datos_venta):
    """
    Registra una nueva venta y descuenta el stock del inventario.
    """
    if db is None:
        return {"error": "No hay conexión a la base de datos"}, 500
        
    items = datos_venta.get("items", [])
    if not items:
        return {"error": "La venta no tiene items"}, 400
    # Obtener la sucursal de los datos_venta
    sucursal_id = datos_venta.get("sucursal_id", "MATRIZ")

    total_venta = 0.0
    items_enriquecidos = []
    for item in items:
        codigo = item.get("codigo_barras")
        cantidad = item.get("cantidad", 1)
        
        producto = db["inventario"].find_one({"codigo_barras": codigo})
        if not producto:
            return {"error": f"Producto con código {codigo} no encontrado"}, 404
            
        stock_sucursales = producto.get("stock_sucursales", {})
        stock_disponible = stock_sucursales.get(sucursal_id, producto.get("stock", 0))
        
        if stock_disponible < cantidad:
            return {"error": f"Stock insuficiente para {producto.get('nombre')} en la sucursal {sucursal_id}"}, 400
            
        # Calcular subtotal
        precio_unit = producto.get("precio_venta", 0.0)
        total_venta += precio_unit * cantidad
        
        # Enriquecer item
        items_enriquecidos.append({
            "codigo_barras": codigo,
            "cantidad": cantidad,
            "nombre": producto.get("nombre", "Producto Desconocido"),
            "precio_unit": precio_unit
        })

    # Descontar stock
    for item in items_enriquecidos:
        codigo = item.get("codigo_barras")
        cantidad = item.get("cantidad", 1)
        db["inventario"].update_one(
            {"codigo_barras": codigo},
            {"$inc": {f"stock_sucursales.{sucursal_id}": -cantidad}}
        )
        
    venta_id = f"V-{str(uuid.uuid4())[:8].upper()}"
    
    # Manejo de pago: opcional, pero si viene debe cubrir el total
    payment = datos_venta.get("payment", {}) or {}
    metodo = payment.get("method")
    importe_pagado = payment.get("amount_paid")

    if metodo and importe_pagado is None:
        return {"error": "Si se especifica método de pago, debe incluirse 'amount_paid'"}, 400

    if importe_pagado is not None:
        try:
            importe_pagado = float(importe_pagado)
        except Exception:
            return {"error": "'amount_paid' debe ser un número"}, 400
        if importe_pagado < total_venta:
            return {"error": "Importe pagado insuficiente"}, 400
        cambio = round(importe_pagado - total_venta, 2)
    else:
        cambio = None

    nueva_venta = {
        "venta_id": venta_id,
        "fecha": datetime.utcnow(),
        "items": items_enriquecidos,
        "total": total_venta,
        "payment": {
            "method": metodo,
            "amount_paid": importe_pagado,
            "change": cambio
        }
    }
    
    db["ventas"].insert_one(nueva_venta)
    
    if "_id" in nueva_venta:
        del nueva_venta["_id"]
        
    return {"mensaje": "Venta registrada exitosamente", "venta": nueva_venta}, 201
