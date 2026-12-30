import os
from dotenv import load_dotenv
from pymongo import MongoClient

# cargar las variables del archivo .env
load_dotenv(override=True)

MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    raise ValueError("No se encontró MONGO_URI en el archivo .env")

# LÍNEA TEMPORAL DE DIAGNÓSTICO (bórrala cuando funcione)
print("URI CARGADA:", repr(MONGO_URI))

#Base de datos remota
db_client = MongoClient(MONGO_URI).game