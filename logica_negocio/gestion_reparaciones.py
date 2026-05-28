from configuracion.base_datos import db
import uuid
from datetime import datetime

from logica_negocio.gestion_clientes import crear_cliente

def registrar_checkin(datos_reparacion):
    """
    Registra un nuevo ticket de reparación en estado 'En revisión'.
    """
    if db is None:
        return {"error": "No hay conexión a la base de datos"}, 500
        
    # Generar un ID de ticket único
    ticket_id = str(uuid.uuid4())[:8].upper()
    
    cliente_data = datos_reparacion.get("cliente", {})
    if cliente_data.get("telefono") and cliente_data.get("nombre"):
        cliente_existente = db["clientes"].find_one({"telefono": cliente_data["telefono"]})
        if not cliente_existente:
            crear_cliente({
                "nombre": cliente_data["nombre"],
                "telefono": cliente_data["telefono"],
                "email": cliente_data.get("email", "")
            })

    nuevo_ticket = {
        "ticket_id": ticket_id,
        "cliente": cliente_data,
        "equipo": datos_reparacion.get("equipo", {}),
        "fecha_entrada": datetime.utcnow(),
        "estado": "En revisión",
        "diagnostico_inicial": datos_reparacion.get("diagnostico_inicial", ""),
        "checklist_ingreso": datos_reparacion.get("checklist_ingreso", {}),
        "presupuesto": datos_reparacion.get("presupuesto", 0.0),
        "refacciones_usadas": [],
        "usuario": datos_reparacion.get("usuario", "admin"),
        "sucursal_id": datos_reparacion.get("sucursal_id", "MATRIZ")
    }
    
    db["reparaciones"].insert_one(nuevo_ticket)
    
    # Remover _id para devolver JSON serializable
    if "_id" in nuevo_ticket:
        del nuevo_ticket["_id"]
        
    return {"mensaje": "Ticket creado exitosamente", "ticket": nuevo_ticket}, 201
