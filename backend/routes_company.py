from functools import wraps
from flask import Blueprint, jsonify, request

from models import (
    create_company_market,
    get_company_by_api_key,
    get_company_market,
    list_company_markets,
)
from pricing_service import PricingService

company_bp = Blueprint("company", __name__)


def require_company_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get("X-API-Key")
        if not api_key:
            return jsonify({"error": "X-API-Key header required"}), 401
        company = get_company_by_api_key(api_key)
        if not company:
            return jsonify({"error": "Invalid API key"}), 401
        request.company = company
        return f(*args, **kwargs)
    return decorated_function


@company_bp.post("/markets")
@require_company_auth
def create_market():
    payload = request.get_json() or {}
    required = ["question"]
    if any(not payload.get(r) for r in required):
        return jsonify({"error": "question required"}), 400
    market = create_company_market(request.company["id"], payload)
    market["prices"] = PricingService.get_prices(market["id"])
    return jsonify({"market": market}), 201


@company_bp.get("/markets")
@require_company_auth
def list_markets():
    markets = list_company_markets(request.company["id"])
    enriched = []
    for m in markets:
        try:
            prices = PricingService.get_prices(m["id"])
        except Exception:
            prices = {"yes": 0.5, "no": 0.5}
        enriched.append({**m, "prices": prices})
    return jsonify({"markets": enriched})


@company_bp.get("/markets/<int:market_id>")
@require_company_auth
def get_one_market(market_id: int):
    market = get_company_market(request.company["id"], market_id)
    if not market:
        return jsonify({"error": "Market not found or not owned by company"}), 404
    market["prices"] = PricingService.get_prices(market_id)
    return jsonify({"market": market})


@company_bp.get("/markets/<int:market_id>/probability")
@require_company_auth
def get_probability(market_id: int):
    market = get_company_market(request.company["id"], market_id)
    if not market:
        return jsonify({"error": "Market not found or not owned by company"}), 404
    prices = PricingService.get_prices(market_id)
    return jsonify({"yes_probability": prices["yes"], "no_probability": prices["no"]})