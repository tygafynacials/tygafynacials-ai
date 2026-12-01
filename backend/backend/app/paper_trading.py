"""In-memory paper trading; records reset when the server restarts."""
from datetime import datetime, timezone
from uuid import uuid4
from .risk import validate_paper_order

SIMULATED_EQUITY = 10_000.00
_orders: list[dict] = []

def list_orders() -> list[dict]:
    return list(_orders)

def create_order(symbol: str, side: str, risk_amount: float) -> dict:
    ok, reason = validate_paper_order(
        equity=SIMULATED_EQUITY, risk_amount=risk_amount, daily_loss_pct=0.0)
    if not ok:
        raise ValueError(reason)
    order = {"id": str(uuid4()), "symbol": symbol.upper(),
             "side": side.lower(), "risk_amount": round(risk_amount, 2),
             "status": "paper_open",
             "created_at": datetime.now(timezone.utc).isoformat(),
             "simulation": True}
    _orders.append(order)
    return order
