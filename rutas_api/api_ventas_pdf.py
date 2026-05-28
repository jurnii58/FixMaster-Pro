from flask import Blueprint, jsonify, send_file
from io import BytesIO
from configuracion.base_datos import db
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import base64

ventas_pdf_bp = Blueprint('ventas_pdf_bp', __name__)


@ventas_pdf_bp.route('/api/ventas/<venta_id>/pdf', methods=['GET'])
def venta_pdf(venta_id):
    venta = db['ventas'].find_one({'venta_id': venta_id}, {'_id':0})
    if not venta:
        return jsonify({'error':'Venta no encontrada'}), 404
    pdf = generar_pdf_venta(venta)
    return send_file(BytesIO(pdf), mimetype='application/pdf', download_name=f"venta_{venta_id}.pdf")


def generar_pdf_venta(venta):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    import textwrap
    
    buffer = BytesIO()
    width, height = letter
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Header
    c.setFillColor(colors.HexColor("#b100ff"))
    c.setFont('Helvetica-Bold', 24)
    c.drawString(50, height - 50, "Incel")
    
    c.setFillColor(colors.black)
    c.setFont('Helvetica', 10)
    sucursal = venta.get('sucursal_id', 'MATRIZ')
    c.drawString(50, height - 70, f"Sucursal: {sucursal}")
    c.drawString(50, height - 85, "Comprobante de Venta")
    
    # Folio and Date right aligned
    c.setFont('Helvetica-Bold', 12)
    c.drawRightString(width - 50, height - 50, f"Folio: {venta.get('venta_id')}")
    c.setFont('Helvetica', 10)
    c.drawRightString(width - 50, height - 70, f"Fecha: {venta.get('fecha')}")
    
    c.setStrokeColor(colors.lightgrey)
    c.line(50, height - 100, width - 50, height - 100)
    
    # Table Header
    y = height - 130
    c.setFont('Helvetica-Bold', 10)
    c.drawString(50, y, "Cant.")
    c.drawString(100, y, "Descripción")
    c.drawRightString(width - 150, y, "Precio Unit.")
    c.drawRightString(width - 50, y, "Subtotal")
    
    y -= 10
    c.line(50, y, width - 50, y)
    y -= 20
    
    c.setFont('Helvetica', 10)
    for item in venta.get('items', []):
        qty = float(item.get('cantidad', 1))
        name = str(item.get('nombre', item.get('codigo_barras', '')))
        price = float(item.get('precio', item.get('precio_unit', 0.0)))
        subtotal = qty * price
        
        c.drawString(50, y, str(int(qty)))
        
        # Wrap description if too long
        lines = textwrap.wrap(name, width=50)
        for i, line in enumerate(lines):
            c.drawString(100, y - (i*12), line)
            
        c.drawRightString(width - 150, y, f"${price:,.2f}")
        c.drawRightString(width - 50, y, f"${subtotal:,.2f}")
        
        y -= (len(lines) * 12) + 10
        if y < 150:
            c.showPage()
            c.setFont('Helvetica', 10)
            y = height - 80
            
    c.setStrokeColor(colors.lightgrey)
    c.line(50, y, width - 50, y)
    y -= 30
    
    # Totals
    total = float(venta.get('total', 0.0))
    c.setFont('Helvetica-Bold', 12)
    c.drawString(width - 250, y, "Total a Pagar:")
    c.setFillColor(colors.HexColor("#00aa00"))
    c.setFont('Helvetica-Bold', 14)
    c.drawRightString(width - 50, y, f"${total:,.2f}")
    c.setFillColor(colors.black)
    
    y -= 25
    payment = venta.get('payment', {})
    if not isinstance(payment, dict):
        payment = {}
    metodo = payment.get('method', 'Efectivo')
    importe_pagado = payment.get('amount_paid')
    cambio = payment.get('change')
    
    c.setFont('Helvetica', 10)
    c.drawString(width - 250, y, f"Método de pago: {metodo}")
    
    if importe_pagado is not None and cambio is not None:
        y -= 20
        c.drawString(width - 250, y, "Monto Pagado:")
        c.drawRightString(width - 50, y, f"${float(importe_pagado):,.2f}")
        y -= 20
        c.setFont('Helvetica-Bold', 10)
        c.drawString(width - 250, y, "Cambio:")
        c.drawRightString(width - 50, y, f"${float(cambio):,.2f}")
        c.setFont('Helvetica', 10)
    
    y -= 60
    c.setFont('Helvetica-Oblique', 10)
    c.drawCentredString(width / 2.0, 50, "¡Gracias por su compra en Incel!")
    
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()
