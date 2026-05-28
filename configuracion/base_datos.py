from pymongo import MongoClient
import os
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env
load_dotenv()

# Configuración de la base de datos MongoDB
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DATABASE_NAME = "puntoventa"

try:
    client = MongoClient(MONGO_URI)
    db = client[DATABASE_NAME]
    print("Conexión a MongoDB exitosa.")
except Exception as e:
    print(f"Error conectando a MongoDB: {e}")
    db = None
