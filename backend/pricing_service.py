import math
from typing import Dict

from models import get_market, update_market_shares


class PricingService:
    """
    Simple LMSR-inspired market maker.
    """

    @staticmethod
    def _cost(q_yes: float, q_no: float, b: float) -> float:
        return b * math.log(math.exp(q_yes / b) + math.exp(q_no / b))

    @staticmethod
    def get_prices(market_id: int) -> Dict[str, float]:
        market = get_market(market_id)
        if not market:
            raise ValueError("Market not found")
        b = float(market.get("liquidity", 12.0))
        q_yes = float(market.get("yes_shares", 0))
        q_no = float(market.get("no_shares", 0))
        denom = math.exp(q_yes / b) + math.exp(q_no / b)
        price_yes = math.exp(q_yes / b) / denom
        price_no = math.exp(q_no / b) / denom
        return {"yes": price_yes, "no": price_no}

    @staticmethod
    def quote_order(market_id: int, side: str, size: float) -> Dict[str, float]:
        market = get_market(market_id)
        if not market:
            raise ValueError("Market not found")
        b = float(market.get("liquidity", 12.0))
        q_yes = float(market.get("yes_shares", 0))
        q_no = float(market.get("no_shares", 0))
        if side == "yes":
            new_cost = PricingService._cost(q_yes + size, q_no, b)
        else:
            new_cost = PricingService._cost(q_yes, q_no + size, b)
        old_cost = PricingService._cost(q_yes, q_no, b)
        cost = new_cost - old_cost
        prices_after = PricingService.get_prices_after(market_id, side, size)
        return {"cost": cost, "prices_after": prices_after}

    @staticmethod
    def get_prices_after(market_id: int, side: str, size: float) -> Dict[str, float]:
        market = get_market(market_id)
        if not market:
            raise ValueError("Market not found")
        b = float(market.get("liquidity", 12.0))
        q_yes = float(market.get("yes_shares", 0))
        q_no = float(market.get("no_shares", 0))
        if side == "yes":
            q_yes += size
        else:
            q_no += size
        denom = math.exp(q_yes / b) + math.exp(q_no / b)
        return {
            "yes": math.exp(q_yes / b) / denom,
            "no": math.exp(q_no / b) / denom,
        }

    @staticmethod
    def execute_order(market_id: int, side: str, size: float) -> Dict[str, float]:
        quote = PricingService.quote_order(market_id, side, size)
        if side == "yes":
            update_market_shares(market_id, yes_delta=size)
        else:
            update_market_shares(market_id, no_delta=size)
        return {"cost": quote["cost"], "prices_after": quote["prices_after"]}
import math
from typing import Dict

from models import get_market, update_market_shares


class PricingService:
    """
    Simple LMSR-inspired market maker.
    """

    @staticmethod
    def _cost(q_yes: float, q_no: float, b: float) -> float:
        return b * math.log(math.exp(q_yes / b) + math.exp(q_no / b))

    @staticmethod
    def get_prices(market_id: int) -> Dict[str, float]:
        market = get_market(market_id)
        if not market:
            raise ValueError("Market not found")
        b = float(market.get("liquidity", 12.0))
        q_yes = float(market.get("yes_shares", 0))
        q_no = float(market.get("no_shares", 0))
        denom = math.exp(q_yes / b) + math.exp(q_no / b)
        price_yes = math.exp(q_yes / b) / denom
        price_no = math.exp(q_no / b) / denom
        return {"yes": price_yes, "no": price_no}

    @staticmethod
    def quote_order(market_id: int, side: str, size: float) -> Dict[str, float]:
        market = get_market(market_id)
        if not market:
            raise ValueError("Market not found")
        b = float(market.get("liquidity", 12.0))
        q_yes = float(market.get("yes_shares", 0))
        q_no = float(market.get("no_shares", 0))
        if side == "yes":
            new_cost = PricingService._cost(q_yes + size, q_no, b)
        else:
            new_cost = PricingService._cost(q_yes, q_no + size, b)
        old_cost = PricingService._cost(q_yes, q_no, b)
        cost = new_cost - old_cost
        prices_after = PricingService.get_prices_after(market_id, side, size)
        return {"cost": cost, "prices_after": prices_after}

    @staticmethod
    def get_prices_after(market_id: int, side: str, size: float) -> Dict[str, float]:
        market = get_market(market_id)
        if not market:
            raise ValueError("Market not found")
        b = float(market.get("liquidity", 12.0))
        q_yes = float(market.get("yes_shares", 0))
        q_no = float(market.get("no_shares", 0))
        if side == "yes":
            q_yes += size
        else:
            q_no += size
        denom = math.exp(q_yes / b) + math.exp(q_no / b)
        return {
            "yes": math.exp(q_yes / b) / denom,
            "no": math.exp(q_no / b) / denom,
        }

    @staticmethod
    def execute_order(market_id: int, side: str, size: float) -> Dict[str, float]:
        quote = PricingService.quote_order(market_id, side, size)
        if side == "yes":
            update_market_shares(market_id, yes_delta=size)
        else:
            update_market_shares(market_id, no_delta=size)
        return {"cost": quote["cost"], "prices_after": quote["prices_after"]}

