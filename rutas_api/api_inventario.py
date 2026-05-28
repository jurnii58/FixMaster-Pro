from flask import Blueprint, jsonify, request
from configuracion.base_datos import db
from logica_negocio.utils_auth import require_auth, require_admin, registrar_auditoria

inventario_bp = Blueprint('inventario_bp', __name__)


@inventario_bp.route('/api/inventario', methods=['GET'])
@require_auth
def listar_inventario():
    """Listar inventario. Opcional query param 'tipo' = producto|refaccion"""
    tipo = request.args.get('tipo')
    query = {}
    if tipo:
        query['tipo'] = tipo
    productos = list(db['inventario'].find(query, {"_id": 0}))
    
    # Process stock based on user branch
    if request.user.get('role') != 'admin':
        sucursal_id = request.user.get('sucursal_id', 'MATRIZ')
        for p in productos:
            stock_sucursales = p.get('stock_sucursales', {})
            p['stock'] = stock_sucursales.get(sucursal_id, p.get('stock', 0))
    else:
        for p in productos:
            stock_sucursales = p.get('stock_sucursales', {})
            if stock_sucursales:
                p['stock'] = sum(stock_sucursales.values())
            
    return jsonify(productos), 200

@inventario_bp.route('/api/inventario/traspaso', methods=['POST'])
@require_admin
def realizar_traspaso():
    datos = request.json
    codigo = datos.get('codigo_barras')
    origen = datos.get('origen', 'MATRIZ')
    destino = datos.get('destino')
    cantidad = int(datos.get('cantidad', 0))
    
    if not all([codigo, origen, destino, cantidad]) or cantidad <= 0:
        return jsonify({"error": "Datos inválidos"}), 400
        
    producto = db['inventario'].find_one({
        "$or": [
            {"codigo_barras": codigo},
            {"nombre": codigo}
        ]
    })
    if not producto:
        return jsonify({"error": "Producto no encontrado"}), 404
        
    stock_origen = producto.get('stock_sucursales', {}).get(origen, producto.get('stock', 0))
    if stock_origen < cantidad:
        return jsonify({"error": f"Stock insuficiente en {origen}"}), 400
        
    db['inventario'].update_one(
        {"codigo_barras": producto["codigo_barras"]},
        {
            "$inc": {
                f"stock_sucursales.{origen}": -cantidad,
                f"stock_sucursales.{destino}": cantidad
            }
        }
    )
    
    registrar_auditoria(
        request.user['username'], 
        "GLOBAL", 
        "Traspaso de Inventario", 
        f"Enviado {cantidad} u. de {producto['nombre']} de {origen} a {destino}"
    )
    
    return jsonify({"mensaje": "Traspaso completado"}), 200



@inventario_bp.route('/api/inventario/escanear/<codigo>', methods=['GET'])
@require_auth
def escanear_producto(codigo):
    """Buscar por código de barras"""
    producto = db['inventario'].find_one({
        "$or": [
            {'codigo_barras': codigo},
            {'nombre': codigo}
        ]
    }, {'_id': 0})
    if producto:
        if request.user.get('role') != 'admin':
            sucursal_id = request.user.get('sucursal_id', 'MATRIZ')
            stock_sucursales = producto.get('stock_sucursales', {})
            producto['stock'] = stock_sucursales.get(sucursal_id, producto.get('stock', 0))
        else:
            stock_sucursales = producto.get('stock_sucursales', {})
            if stock_sucursales:
                producto['stock'] = sum(stock_sucursales.values())
        return jsonify(producto), 200
    else:
        return jsonify({'mensaje': 'Producto no encontrado'}), 404


@inventario_bp.route('/api/inventario/buscar', methods=['GET'])
def buscar_inventario():
    q = request.args.get('q', '')
    if not q:
        return jsonify([]), 200
    regex = {'$regex': q, '$options': 'i'}
    resultados = list(db['inventario'].find({ '$or': [ {'nombre': regex}, {'codigo_barras': regex} ] }, {'_id':0}))
    return jsonify(resultados), 200


@inventario_bp.route('/api/inventario/nuevo', methods=['POST'])
@require_auth
def crear_inventario():
    data = request.get_json()
    required = ['codigo_barras','nombre','tipo']
    if not data or not all(k in data for k in required):
        return jsonify({'error':'Faltan campos obligatorios'}), 400
    # prevent duplicates
    if db['inventario'].find_one({'codigo_barras': data['codigo_barras']}):
        return jsonify({'error':'Código ya existe'}), 400
    
    sucursal_id = data.get("sucursal_id", "MATRIZ")
    stock_inicial = int(data.get('stock',0))
    
    item = {
        'codigo_barras': data['codigo_barras'],
        'nombre': data.get('nombre'),
        'tipo': data.get('tipo'),
        'stock': stock_inicial,
        'stock_sucursales': {sucursal_id: stock_inicial},
        'precio_venta': float(data.get('precio_venta',0.0)),
        'meta': data.get('meta',{})
    }
    db['inventario'].insert_one(item)
    item.pop('_id', None)
    return jsonify({'mensaje':'Item creado','item': item}), 201


@inventario_bp.route('/api/inventario/<codigo>', methods=['PUT'])
def actualizar_inventario(codigo):
    data = request.get_json()
    if not data:
        return jsonify({'error':'No hay datos'}), 400
    update = {}
    for f in ['nombre','tipo','stock','precio_venta','meta']:
        if f in data:
            update[f] = data[f]
    if 'stock' in update:
        update['stock'] = int(update['stock'])
    if 'precio_venta' in update:
        update['precio_venta'] = float(update['precio_venta'])
    res = db['inventario'].update_one({'codigo_barras': codigo}, {'$set': update})
    if res.matched_count == 0:
        return jsonify({'error':'No encontrado'}), 404
    return jsonify({'mensaje':'Actualizado'}), 200

@inventario_bp.route('/api/inventario/<codigo>', methods=['DELETE'])
@require_auth
def eliminar_inventario(codigo):
    # Depending on roles, you might want @require_admin, but I'll allow @require_auth since employees can create.
    # Alternatively restrict deleting to admin. Let's make it @require_admin to be safe.
    if request.user.get('role') != 'admin':
        return jsonify({'error': 'Solo administradores pueden eliminar'}), 403
    res = db['inventario'].delete_one({'codigo_barras': codigo})
    if res.deleted_count == 0:
        return jsonify({'error':'No encontrado'}), 404
    return jsonify({'mensaje':'Eliminado exitosamente'}), 200


@inventario_bp.route('/api/servicios', methods=['GET'])
def listar_servicios():
    servicios = list(db['servicios'].find({}, {'_id':0}))
    return jsonify(servicios), 200


@inventario_bp.route('/api/servicios/nuevo', methods=['POST'])
def crear_servicio():
    data = request.get_json()
    if not data or 'nombre' not in data or 'precio' not in data:
        return jsonify({'error':'Faltan campos'}), 400
    servicio = {'nombre': data['nombre'], 'precio': float(data['precio']), 'codigo': data.get('codigo')}
    db['servicios'].insert_one(servicio)
    return jsonify({'mensaje':'Servicio creado','servicio':servicio}), 201
