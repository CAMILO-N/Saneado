# Tienda distribuida (version saneada)

Repositorio de la tienda basada en microservicios con el control de seguridad
aplicado: las credenciales se leen de variables de entorno / gestor de secretos
y no hay secretos embebidos en el codigo ni en el historial.

El workflow de GitHub Actions `.github/workflows/secret-scan.yml` ejecuta en cada
push un escaneo de secretos (`ci_scan.py`) sobre los archivos y todo el historial.
Si no encuentra credenciales, el pipeline pasa en verde.
