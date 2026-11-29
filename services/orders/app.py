from flask import Flask, request, jsonify
import jwt
import os
import requests

app = Flask(__name__)

JWT_SIGNING_KEY = os.environ["JWT_SIGNING_KEY"]
PAYMENTS_URL = os.environ.get("PAYMENTS_URL", "http://payments:8082")


def token_servicio(role="user"):
    return jwt.encode(
        {"service": "orders", "role": role}, JWT_SIGNING_KEY, algorithm="HS256"
    )


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/order", methods=["POST"])
def order():
    monto = request.json.get("amount", 0)
    headers = {"Authorization": f"Bearer {token_servicio()}"}
    r = requests.post(f"{PAYMENTS_URL}/charge", json={"amount": monto}, headers=headers)
    return jsonify({"order": "creada", "pago": r.json()})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8081)
