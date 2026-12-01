"""Risk checks for the paper-trading simulator only."""
from dataclasses import dataclass

@dataclass(frozen=True)
class RiskSettings:
    max_risk_per_trade_pct: float = 1.0
    max_daily_loss_pct: float = 3.0

def validate_paper_order(*, equity: float, risk_amount: float,
                         daily_loss_pct: float,
                         settings: RiskSettings = RiskSettings()) -> tuple[bool, str]:
    if equity <= 0:
        return False, "Equity must be greater than zero."
    if risk_amount <= 0:
        return False, "Risk amount must be greater than zero."
    if risk_amount / equity * 100 > settings.max_risk_per_trade_pct:
        return False, f"Risk per trade exceeds {settings.max_risk_per_trade_pct:.2f}%."
    if daily_loss_pct >= settings.max_daily_loss_pct:
        return False, f"Daily loss limit of {settings.max_daily_loss_pct:.2f}% reached."
    return True, "Paper-trade risk checks passed."
