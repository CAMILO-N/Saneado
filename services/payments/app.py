from flask import Flask, request, jsonify
import jwt
from config import JWT_SIGNING_KEY

app = Flask(__name__)

# Base de clientes simulada (en un sistema real vendria de postgres)
CUSTOMERS = [
    {"id": 1, "name": "Ana Torres", "card": "4111-****-****-1234"},
    {"id": 2, "name": "Luis Pardo", "card": "5500-****-****-9876"},
]


def verificar_token(req):
    auth = req.headers.get("Authorization", "")
    if not auth.startswith("Bearer "):
        return None
    token = auth.split(" ", 1)[1]
    try:
        return jwt.decode(token, JWT_SIGNING_KEY, algorithms=["HS256"])
    except jwt.InvalidTokenError:
        return None


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/charge", methods=["POST"])
def charge():
    datos = verificar_token(request)
    if not datos:
        return jsonify({"error": "token invalido"}), 401
    monto = request.json.get("amount")
    return jsonify({"status": "cobrado", "amount": monto, "por": datos.get("service")})


@app.route("/admin/customers")
def admin_customers():
    datos = verificar_token(request)
    if not datos:
        return jsonify({"error": "token invalido"}), 401
    # Confia en cualquier token valido cuyo claim role sea admin.
    if datos.get("role") != "admin":
        return jsonify({"error": "requiere admin"}), 403
    return jsonify({"customers": CUSTOMERS})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8082)
