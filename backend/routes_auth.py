from flask import Blueprint, jsonify, request

from models import create_user, get_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/bootstrap")
def bootstrap():
    data = request.get_json() or {}
    address = (data.get("address") or "").lower()
    if not address:
        return jsonify({"error": "wallet address required"}), 400
    user = get_user(address)
    if not user:
        user = create_user(address)
    return jsonify({"user": user})
from flask import Blueprint, jsonify, request

from models import create_user, get_user

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/bootstrap")
def bootstrap():
    data = request.get_json() or {}
    address = (data.get("address") or "").lower()
    if not address:
        return jsonify({"error": "wallet address required"}), 400
    user = get_user(address)
    if not user:
        user = create_user(address)
    return jsonify({"user": user})

