from flask import Blueprint, request, jsonify, send_file
from logica_negocio.gestion_reportes import corte_de_caja, top_modelos, fallas_comunes
from logica_negocio.utils_auth import require_auth
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

reportes_bp = Blueprint('reportes_bp', __name__)

@reportes_bp.route('/api/reportes/corte', methods=['GET'])
@require_auth
def api_corte():
    fecha = request.args.get('date')
    rango = request.args.get('rango', 'dia')
    sucursal_id = request.args.get('sucursal_id')
    
    if request.user.get('role') != 'admin':
        sucursal_id = request.user.get('sucursal_id', 'MATRIZ')
        
    resumen, status = corte_de_caja(fecha, rango, sucursal_id)
    return jsonify(resumen), status

@reportes_bp.route('/api/reportes/corte/pdf', methods=['GET'])
@require_auth
def api_corte_pdf():
    from reportlab.lib import colors
    
    fecha = request.args.get('date')
    rango = request.args.get('rango', 'dia')
    sucursal_id = request.args.get('sucursal_id')
    
    if request.user.get('role') != 'admin':
        sucursal_id = request.user.get('sucursal_id', 'MATRIZ')
        
    resumen, status = corte_de_caja(fecha, rango, sucursal_id)
    
    if status != 200:
        return jsonify(resumen), status
        
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    color_primary = colors.HexColor("#00f0ff")
    color_secondary = colors.HexColor("#9b2cfa")
    color_dark = colors.HexColor("#1e1e24")
    color_gray = colors.HexColor("#f4f4f9")
    color_text = colors.HexColor("#333333")
    
    # Banner superior
    c.setFillColor(color_dark)
    c.rect(0, height - 80, width, 80, fill=1, stroke=0)
    
    # Barra de acento
    c.setFillColor(color_primary)
    c.rect(0, height - 85, width, 5, fill=1, stroke=0)
    
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(40, height - 45, "FIXMASTER PRO")
    
    c.setFont("Helvetica", 14)
    c.drawString(40, height - 65, f"Reporte Financiero: {rango.upper()}")
    
    fecha_dt = resumen.get('fecha', '')
    if 'T' in fecha_dt:
        fecha_dt = fecha_dt.split('T')[0]
    
    c.setFont("Helvetica", 12)
    c.drawRightString(width - 40, height - 50, "Fecha del Periodo:")
    c.setFont("Helvetica-Bold", 12)
    c.drawRightString(width - 40, height - 65, fecha_dt)
    
    # Resumen Financiero
    y_pos = height - 130
    
    c.setFillColor(color_gray)
    c.roundRect(40, y_pos - 60, (width-100)/2, 70, 8, fill=1, stroke=0)
    c.setFillColor(color_secondary)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(55, y_pos - 15, "TOTAL INGRESOS (VENTAS)")
    c.setFillColor(color_text)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(55, y_pos - 45, f"${resumen.get('ventas_total', 0):,.2f}")
    
    c.setFillColor(color_gray)
    c.roundRect(50 + (width-100)/2, y_pos - 60, (width-100)/2, 70, 8, fill=1, stroke=0)
    c.setFillColor(color_primary)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(65 + (width-100)/2, y_pos - 15, "ORDENES DE REPARACION")
    c.setFillColor(color_text)
    c.setFont("Helvetica-Bold", 22)
    c.drawString(65 + (width-100)/2, y_pos - 45, f"{resumen.get('reparaciones_count', 0)}")
    
    y_pos -= 100
    
    # Métricas
    c.setFillColor(color_dark)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y_pos, "Métricas de Volumen")
    c.setStrokeColor(color_secondary)
    c.setLineWidth(1.5)
    c.line(40, y_pos - 5, width - 40, y_pos - 5)
    
    y_pos -= 30
    c.setFillColor(color_text)
    c.setFont("Helvetica", 12)
    c.drawString(50, y_pos, f"Cantidad de Ventas Cerradas: {resumen.get('ventas_count', 0)}")
    
    y_pos -= 40
    
    # Pagos
    c.setFillColor(color_dark)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, y_pos, "Desglose por Método de Pago (Ventas)")
    c.setStrokeColor(color_primary)
    c.line(40, y_pos - 5, width - 40, y_pos - 5)
    
    y_pos -= 30
    pagos = resumen.get('pagos', {})
    if not pagos:
        c.setFillColor(colors.gray)
        c.setFont("Helvetica-Oblique", 12)
        c.drawString(50, y_pos, "No hay pagos registrados en este periodo.")
    else:
        c.setFillColor(color_text)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y_pos, "Método de Pago")
        c.drawRightString(width - 50, y_pos, "Monto Total")
        y_pos -= 10
        c.setStrokeColor(colors.lightgrey)
        c.setLineWidth(0.5)
        c.line(50, y_pos, width - 50, y_pos)
        y_pos -= 25
        
        c.setFont("Helvetica", 12)
        for metodo, total in pagos.items():
            c.drawString(50, y_pos, str(metodo).upper())
            c.drawRightString(width - 50, y_pos, f"${total:,.2f}")
            y_pos -= 20
            c.line(50, y_pos+10, width - 50, y_pos+10)
            
    # Footer
    c.setFillColor(colors.gray)
    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, 30, "Reporte confidencial generado por FixMaster Pro")
            
    c.save()
    buffer.seek(0)
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=f"Reporte_Caja_{rango}.pdf",
        mimetype='application/pdf'
    )

@reportes_bp.route('/api/reportes/analitica/top-modelos', methods=['GET'])
def api_top_modelos():
    limit = request.args.get('limit', 10)
    data, status = top_modelos(limit)
    return jsonify(data), status

@reportes_bp.route('/api/reportes/analitica/fallas', methods=['GET'])
def api_fallas():
    limit = request.args.get('limit', 10)
    data, status = fallas_comunes(limit)
    return jsonify(data), status
