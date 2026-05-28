from configuracion.base_datos import db

def buscar_producto_por_codigo(codigo):
    """
    Busca un producto en la base de datos por su código de barras.
    """
    if db is None:
        return {"error": "No hay conexión a la base de datos"}, 500
        
    producto = db["inventario"].find_one({"codigo_barras": codigo}, {"_id": 0})
    if producto:
        return producto, 200
    else:
        return {"mensaje": "Producto no encontrado"}, 404

def listar_productos():
    """
    Lista todos los productos del inventario.
    """
    if db is None:
        return {"error": "No hay conexión a la base de datos"}, 500
        
    productos = list(db["inventario"].find({}, {"_id": 0}))
    return productos, 200
