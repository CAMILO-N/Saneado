import os

# La clave de firma y la cadena de conexion se leen del gestor de secretos
# o de las variables de entorno. No se guardan valores por defecto en el codigo.
JWT_SIGNING_KEY = os.environ["JWT_SIGNING_KEY"]
DATABASE_URL = os.environ["DATABASE_URL"]
