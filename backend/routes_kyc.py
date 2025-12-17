from flask import Blueprint, jsonify, request

from kyc import fetch_status, submit_kyc

kyc_bp = Blueprint("kyc", __name__)


@kyc_bp.post("/submit")
def submit():
    payload = request.get_json() or {}
    address = (payload.get("address") or "").lower()
    if not address:
        return jsonify({"error": "address required"}), 400
    face = payload.get("face_image", "")
    doc = payload.get("document_image", "")
    result = submit_kyc(address, face, doc)
    return jsonify({"status": result["status"]})


@kyc_bp.get("/status")
def status():
    address = (request.args.get("address") or "").lower()
    if not address:
        return jsonify({"error": "address required"}), 400
    return jsonify(fetch_status(address))
from flask import Blueprint, jsonify, request

from kyc import fetch_status, submit_kyc

kyc_bp = Blueprint("kyc", __name__)


@kyc_bp.post("/submit")
def submit():
    payload = request.get_json() or {}
    address = (payload.get("address") or "").lower()
    if not address:
        return jsonify({"error": "address required"}), 400
    face = payload.get("face_image", "")
    doc = payload.get("document_image", "")
    result = submit_kyc(address, face, doc)
    return jsonify({"status": result["status"]})


@kyc_bp.get("/status")
def status():
    address = (request.args.get("address") or "").lower()
    if not address:
        return jsonify({"error": "address required"}), 400
    return jsonify(fetch_status(address))

