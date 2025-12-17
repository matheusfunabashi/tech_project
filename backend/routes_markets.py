from datetime import datetime
from flask import Blueprint, jsonify, request

from models import create_market, get_market, list_markets, resolve_market, settle_positions
from pricing_service import PricingService

markets_bp = Blueprint("markets", __name__)


@markets_bp.get("/")
def all_markets():
    markets = list_markets()
    enriched = []
    for m in markets:
        try:
            prices = PricingService.get_prices(m["id"])
        except Exception:
            prices = {"yes": 0.5, "no": 0.5}
        enriched.append({**m, "prices": prices})
    return jsonify({"markets": enriched})


@markets_bp.post("/")
def create():
    payload = request.get_json() or {}
    required = ["question", "description", "category", "close_time"]
    if any(not payload.get(r) for r in required):
        return jsonify({"error": "question, description, category, close_time required"}), 400
    market = create_market(payload)
    market["prices"] = PricingService.get_prices(market["id"])
    return jsonify({"market": market}), 201


@markets_bp.get("/<int:market_id>")
def get_one(market_id: int):
    market = get_market(market_id)
    if not market:
        return jsonify({"error": "Market not found"}), 404
    market["prices"] = PricingService.get_prices(market_id)
    return jsonify({"market": market})


@markets_bp.post("/<int:market_id>/resolve")
def resolve(market_id: int):
    payload = request.get_json() or {}
    outcome = (payload.get("outcome") or "").lower()
    if outcome not in ["yes", "no"]:
        return jsonify({"error": "Outcome must be yes or no"}), 400
    market = get_market(market_id)
    if not market:
        return jsonify({"error": "Market not found"}), 404
    if market.get("status") == "resolved":
        return jsonify({"error": "Already resolved"}), 400
    updated = resolve_market(market_id, outcome)
    payouts = settle_positions(market_id, outcome)
    updated["prices"] = PricingService.get_prices(market_id)
    return jsonify({"market": updated, "payouts": payouts})
from datetime import datetime
from flask import Blueprint, jsonify, request

from models import create_market, get_market, list_markets, resolve_market, settle_positions
from pricing_service import PricingService

markets_bp = Blueprint("markets", __name__)


@markets_bp.get("/")
def all_markets():
    markets = list_markets()
    enriched = []
    for m in markets:
        try:
            prices = PricingService.get_prices(m["id"])
        except Exception:
            prices = {"yes": 0.5, "no": 0.5}
        enriched.append({**m, "prices": prices})
    return jsonify({"markets": enriched})


@markets_bp.post("/")
def create():
    payload = request.get_json() or {}
    required = ["question", "description", "category", "close_time"]
    if any(not payload.get(r) for r in required):
        return jsonify({"error": "question, description, category, close_time required"}), 400
    market = create_market(payload)
    market["prices"] = PricingService.get_prices(market["id"])
    return jsonify({"market": market}), 201


@markets_bp.get("/<int:market_id>")
def get_one(market_id: int):
    market = get_market(market_id)
    if not market:
        return jsonify({"error": "Market not found"}), 404
    market["prices"] = PricingService.get_prices(market_id)
    return jsonify({"market": market})


@markets_bp.post("/<int:market_id>/resolve")
def resolve(market_id: int):
    payload = request.get_json() or {}
    outcome = (payload.get("outcome") or "").lower()
    if outcome not in ["yes", "no"]:
        return jsonify({"error": "Outcome must be yes or no"}), 400
    market = get_market(market_id)
    if not market:
        return jsonify({"error": "Market not found"}), 404
    if market.get("status") == "resolved":
        return jsonify({"error": "Already resolved"}), 400
    updated = resolve_market(market_id, outcome)
    payouts = settle_positions(market_id, outcome)
    updated["prices"] = PricingService.get_prices(market_id)
    return jsonify({"market": updated, "payouts": payouts})

