from flask import Blueprint, request, jsonify
from logica_negocio.gestion_reparaciones import registrar_checkin
from configuracion.base_datos import db
from logica_negocio.utils_auth import require_auth, registrar_auditoria
import base64
import os
from reportlab.pdfgen import canvas
from io import BytesIO

reparaciones_bp = Blueprint('reparaciones_bp', __name__)

@reparaciones_bp.route('/api/reparaciones/fecha/<fecha>', methods=['GET'])
@require_auth
def get_reparaciones_by_date(fecha):
    try:
        # fecha is expected in YYYY-MM-DD
        query = {"fecha_entrada": {"$regex": f"^{fecha}"}}
        if request.user.get('role') != 'admin':
            query['sucursal_id'] = request.user.get('sucursal_id', 'MATRIZ')
            
        reps = list(db['reparaciones'].find(query, {"_id": 0}))
        return jsonify(reps), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@reparaciones_bp.route('/api/reparaciones/activas', methods=['GET'])
@require_auth
def get_reparaciones_activas():
    try:
        # Traer todas las reparaciones que NO estén Entregadas ni Canceladas
        query = {"estado": {"$nin": ["Entregado", "Cancelado"]}}
        if request.user.get('role') != 'admin':
            query['sucursal_id'] = request.user.get('sucursal_id', 'MATRIZ')
            
        reps = list(db['reparaciones'].find(query, {"_id": 0}).sort("fecha_entrada", -1))
        return jsonify(reps), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@reparaciones_bp.route('/api/reparaciones/<ticket_id>/estado', methods=['PUT'])
@require_auth
def actualizar_estado(ticket_id):
    try:
        datos = request.get_json()
        nuevo_estado = datos.get('estado')
        if not nuevo_estado:
            return jsonify({"error": "Falta estado"}), 400
            
        # Optional: ensure user has rights to update this branch's tickets, etc.
        # But for now let's just update
        db['reparaciones'].update_one({"ticket_id": ticket_id}, {"$set": {"estado": nuevo_estado}})
        
        # Auditoría
        sucursal = request.user.get('sucursal_id', 'MATRIZ')
        registrar_auditoria(request.user['username'], sucursal, "Cambio de Estado", f"Ticket {ticket_id} a {nuevo_estado}")
        
        return jsonify({"mensaje": "Estado actualizado"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@reparaciones_bp.route('/api/reparaciones/checkin', methods=['POST'])
@require_auth
def checkin_reparacion():
    """
    Endpoint para recibir datos de ingreso y crear un ticket de reparación.
    """
    datos = request.get_json()
    if not datos:
        return jsonify({"error": "No se enviaron datos"}), 400
        
    datos['usuario'] = request.user['username']
    datos['sucursal_id'] = request.user.get('sucursal_id', 'MATRIZ')
        
    # registrar en lógica de negocio
    respuesta, status_code = registrar_checkin(datos)
    if status_code == 201:
        ticket = respuesta.get('ticket')
        
        registrar_auditoria(
            request.user['username'], 
            datos['sucursal_id'], 
            "Orden de Reparación Creada", 
            f"Ticket: {ticket['ticket_id']} - Estado: {ticket['estado']}"
        )
        # Guardar firma si viene en base64 dentro de datos.firma
        firma_b64 = datos.get('firma')
        if firma_b64:
            try:
                # Normalizar y guardar en documento
                db['reparaciones'].update_one({'ticket_id': ticket['ticket_id']}, {'$set': {'firma_base64': firma_b64}})
            except Exception as e:
                print('Error guardando firma:', e)

        # Generar PDF simple del ticket y devolver como base64
        try:
            pdf_bytes = generar_pdf_ticket(ticket, firma_b64)
            pdf_b64 = base64.b64encode(pdf_bytes).decode('utf-8')
            respuesta['ticket_pdf_base64'] = pdf_b64
        except Exception as e:
            print('Error generando PDF:', e)
    return jsonify(respuesta), status_code

def generar_pdf_ticket(ticket, firma_b64=None):
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    import textwrap
    from datetime import datetime
    
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Header
    c.setFillColor(colors.HexColor("#b100ff"))
    c.setFont('Helvetica-Bold', 24)
    c.drawString(50, height - 50, "Incel")
    
    c.setFillColor(colors.black)
    c.setFont('Helvetica', 10)
    sucursal = ticket.get('sucursal_id', 'MATRIZ')
    c.drawString(50, height - 70, f"Sucursal: {sucursal}")
    c.drawString(50, height - 85, "Orden de Reparación")
    
    # Folio and Date right aligned
    c.setFont('Helvetica-Bold', 12)
    c.drawRightString(width - 50, height - 50, f"Folio: {ticket.get('ticket_id')}")
    c.setFont('Helvetica', 10)
    fecha = ticket.get('fecha_entrada', datetime.utcnow())
    if isinstance(fecha, str):
        fecha_str = fecha[:10]
    else:
        fecha_str = fecha.strftime('%d/%m/%Y')
    c.drawRightString(width - 50, height - 70, f"Fecha: {fecha_str}")
    
    c.setStrokeColor(colors.lightgrey)
    c.line(50, height - 100, width - 50, height - 100)
    
    # Client and Device Info
    y = height - 130
    c.setFont('Helvetica-Bold', 12)
    c.drawString(50, y, "Datos del Cliente")
    c.drawString(width/2 + 20, y, "Datos del Equipo")
    
    y -= 20
    c.setFont('Helvetica', 10)
    cliente = ticket.get('cliente', {})
    c.drawString(50, y, f"Nombre: {cliente.get('nombre','-')}")
    c.drawString(50, y - 15, f"Teléfono: {cliente.get('telefono','-')}")
    
    equipo = ticket.get('equipo', {})
    c.drawString(width/2 + 20, y, f"Equipo: {equipo.get('descripcion','-')}")
    imei = equipo.get('imei', '-')
    if not imei: imei = '-'
    c.drawString(width/2 + 20, y - 15, f"IMEI/Serie: {imei}")
    pwd = equipo.get('password', '')
    if pwd: c.drawString(width/2 + 20, y - 30, f"Clave: {pwd}")
    
    y -= 60
    c.setStrokeColor(colors.lightgrey)
    c.line(50, y, width - 50, y)
    
    y -= 30
    c.setFont('Helvetica-Bold', 12)
    c.drawString(50, y, "Detalles de la Reparación")
    
    y -= 20
    c.setFont('Helvetica', 10)
    c.drawString(50, y, "Falla reportada / Diagnóstico inicial:")
    y -= 15
    diag = str(ticket.get('diagnostico_inicial', 'No especificado'))
    lines = textwrap.wrap(diag, width=90)
    for l in lines:
        c.drawString(50, y, l)
        y -= 15
        
    y -= 20
    presupuesto = float(ticket.get('presupuesto', 0.0))
    c.setFont('Helvetica-Bold', 12)
    c.drawString(50, y, "Total Estimado de Reparación:")
    c.setFillColor(colors.HexColor("#00aa00"))
    c.drawString(240, y, f"${presupuesto:,.2f}")
    c.setFillColor(colors.black)
    
    y -= 40
    c.setStrokeColor(colors.lightgrey)
    c.line(50, y, width - 50, y)
    
    y -= 30
    c.setFont('Helvetica-Bold', 10)
    c.drawString(50, y, "Términos y Condiciones")
    y -= 20
    c.setFont('Helvetica', 9)
    c.drawString(50, y, "1. CUALQUIERA DE NUESTRAS REPARACIONES TIENE 15 DÍAS DE GARANTÍA.")
    y -= 15
    c.drawString(50, y, "2. Todo equipo abandonado por más de 30 días será desechado sin responsabilidad para Incel.")
    y -= 15
    c.drawString(50, y, "3. La garantía queda anulada si el equipo presenta rastros de humedad o golpes posteriores.")
    y -= 15
    c.drawString(50, y, "4. Es indispensable presentar este ticket para recoger el equipo o hacer válida la garantía.")
    
    # Signature
    y -= 100
    c.setStrokeColor(colors.black)
    c.line(50, y, 250, y)
    c.drawString(90, y - 15, "Firma de Aceptación del Cliente")
    
    if firma_b64:
        try:
            sig_bytes = base64.b64decode(firma_b64.split(',')[-1])
            sig_io = BytesIO(sig_bytes)
            c.drawImage(sig_io, 75, y + 5, width=150, height=70, preserveAspectRatio=True, mask='auto')
        except Exception as e:
            print('Error incluyendo imagen de firma en PDF:', e)
            
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()
