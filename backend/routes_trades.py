from datetime import datetime
from flask import Blueprint, jsonify, request

from models import (
    get_market,
    get_positions,
    get_user,
    record_trade,
    update_balance,
    upsert_position,
)
from pricing_service import PricingService

trades_bp = Blueprint("trades", __name__)


def _require_open_market(market):
    if not market:
        return "Market not found", 404
    if market.get("status") != "open":
        return "Market is closed or resolved", 400
    close_time = market.get("close_time")
    if close_time and datetime.fromisoformat(close_time) < datetime.utcnow():
        return "Market already closed by time", 400
    return None


@trades_bp.post("/markets/<int:market_id>/buy")
def buy(market_id: int):
    payload = request.get_json() or {}
    address = (payload.get("address") or "").lower()
    side = (payload.get("side") or "").lower()
    size = float(payload.get("size") or 0)
    if side not in ["yes", "no"]:
        return jsonify({"error": "side must be yes or no"}), 400
    if size <= 0:
        return jsonify({"error": "size must be positive"}), 400
    user = get_user(address)
    if not user:
        return jsonify({"error": "user not found"}), 404
    market = get_market(market_id)
    err = _require_open_market(market)
    if err:
        message, code = err if isinstance(err, tuple) else (err, 400)
        return jsonify({"error": message}), code
    # Optional KYC gate for larger trades
    if size > 500 and user.get("kyc_status") != "verified":
        return jsonify({"error": "KYC verification required for large orders"}), 400
    try:
        quote = PricingService.quote_order(market_id, side, size)
    except Exception as exc:  # pragma: no cover - demo simplicity
        return jsonify({"error": str(exc)}), 400
    cost = quote["cost"]
    if cost > user["balance"]:
        return jsonify({"error": "Insufficient balance", "required": cost}), 400
    # Execute
    result = PricingService.execute_order(market_id, side, size)
    update_balance(address, -cost)
    upsert_position(address, market_id, side, size, cost / size)
    record_trade(address, market_id, side, size, cost / size, cost)
    new_user = get_user(address)
    return jsonify(
        {
            "cost": cost,
            "prices_after": result["prices_after"],
            "balance": new_user["balance"],
        }
    )


@trades_bp.get("/users/<address>/positions")
def positions(address: str):
    address = address.lower()
    user = get_user(address)
    if not user:
        return jsonify({"error": "user not found"}), 404
    user_positions = get_positions(address)
    enriched = []
    for pos in user_positions:
        market = get_market(pos["market_id"])
        if not market:
            continue
        prices = PricingService.get_prices(pos["market_id"])
        current_yes = prices["yes"] * pos["yes_shares"]
        current_no = prices["no"] * pos["no_shares"]
        pnl = current_yes + current_no - (
            pos["avg_price_yes"] * pos["yes_shares"] + pos["avg_price_no"] * pos["no_shares"]
        )
        enriched.append({**pos, "market": market, "pnl": pnl, "prices": prices})
    return jsonify({"positions": enriched, "balance": user["balance"]})
from datetime import datetime
from flask import Blueprint, jsonify, request

from models import (
    get_market,
    get_positions,
    get_user,
    record_trade,
    update_balance,
    upsert_position,
)
from pricing_service import PricingService

trades_bp = Blueprint("trades", __name__)


def _require_open_market(market):
    if not market:
        return "Market not found", 404
    if market.get("status") != "open":
        return "Market is closed or resolved", 400
    close_time = market.get("close_time")
    if close_time and datetime.fromisoformat(close_time) < datetime.utcnow():
        return "Market already closed by time", 400
    return None


@trades_bp.post("/markets/<int:market_id>/buy")
def buy(market_id: int):
    payload = request.get_json() or {}
    address = (payload.get("address") or "").lower()
    side = (payload.get("side") or "").lower()
    size = float(payload.get("size") or 0)
    if side not in ["yes", "no"]:
        return jsonify({"error": "side must be yes or no"}), 400
    if size <= 0:
        return jsonify({"error": "size must be positive"}), 400
    user = get_user(address)
    if not user:
        return jsonify({"error": "user not found"}), 404
    market = get_market(market_id)
    err = _require_open_market(market)
    if err:
        message, code = err if isinstance(err, tuple) else (err, 400)
        return jsonify({"error": message}), code
    # Optional KYC gate for larger trades
    if size > 500 and user.get("kyc_status") != "verified":
        return jsonify({"error": "KYC verification required for large orders"}), 400
    try:
        quote = PricingService.quote_order(market_id, side, size)
    except Exception as exc:  # pragma: no cover - demo simplicity
        return jsonify({"error": str(exc)}), 400
    cost = quote["cost"]
    if cost > user["balance"]:
        return jsonify({"error": "Insufficient balance", "required": cost}), 400
    # Execute
    result = PricingService.execute_order(market_id, side, size)
    update_balance(address, -cost)
    upsert_position(address, market_id, side, size, cost / size)
    record_trade(address, market_id, side, size, cost / size, cost)
    new_user = get_user(address)
    return jsonify(
        {
            "cost": cost,
            "prices_after": result["prices_after"],
            "balance": new_user["balance"],
        }
    )


@trades_bp.get("/users/<address>/positions")
def positions(address: str):
    address = address.lower()
    user = get_user(address)
    if not user:
        return jsonify({"error": "user not found"}), 404
    user_positions = get_positions(address)
    enriched = []
    for pos in user_positions:
        market = get_market(pos["market_id"])
        if not market:
            continue
        prices = PricingService.get_prices(pos["market_id"])
        current_yes = prices["yes"] * pos["yes_shares"]
        current_no = prices["no"] * pos["no_shares"]
        pnl = current_yes + current_no - (
            pos["avg_price_yes"] * pos["yes_shares"] + pos["avg_price_no"] * pos["no_shares"]
        )
        enriched.append({**pos, "market": market, "pnl": pnl, "prices": prices})
    return jsonify({"positions": enriched, "balance": user["balance"]})

