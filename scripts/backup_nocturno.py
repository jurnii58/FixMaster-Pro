import os
import json
import zipfile
from datetime import datetime
from pymongo import MongoClient
from bson import json_util
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

# Configuración de base de datos
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DATABASE_NAME = "puntoventa"

# Directorio de respaldos
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(SCRIPT_DIR)
BACKUP_DIR = os.path.join(BASE_DIR, "Respaldos_Automaticos")

if not os.path.exists(BACKUP_DIR):
    os.makedirs(BACKUP_DIR)

def generar_respaldo():
    try:
        print(f"[{datetime.now()}] Iniciando respaldo automático...")
        client = MongoClient(MONGO_URI)
        db = client[DATABASE_NAME]
        
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        zip_filename = os.path.join(BACKUP_DIR, f"Respaldo_Automatico_{timestamp}.zip")
        
        colecciones = db.list_collection_names()
        
        with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zf:
            for coll_name in colecciones:
                documentos = list(db[coll_name].find({}))
                json_data = json.loads(json_util.dumps(documentos))
                json_str = json.dumps(json_data, indent=4, ensure_ascii=False)
                zf.writestr(f"{coll_name}.json", json_str.encode('utf-8'))
                
        print(f"[{datetime.now()}] Respaldo guardado exitosamente en: {zip_filename}")
        
        # Opcional: Eliminar respaldos más antiguos a 30 días
        limpiar_respaldos_antiguos(dias=30)
        
    except Exception as e:
        print(f"[{datetime.now()}] Error generando respaldo: {e}")

def limpiar_respaldos_antiguos(dias=30):
    ahora = datetime.now()
    for archivo in os.listdir(BACKUP_DIR):
        if archivo.endswith(".zip"):
            ruta = os.path.join(BACKUP_DIR, archivo)
            fecha_modificacion = datetime.fromtimestamp(os.path.getmtime(ruta))
            if (ahora - fecha_modificacion).days > dias:
                os.remove(ruta)
                print(f"Archivo antiguo eliminado: {archivo}")

if __name__ == "__main__":
    generar_respaldo()
