"""TYGAFYNACIALS AI - research-only market intelligence.

Accepts historical OHLC candles. No broker connection or live execution.
"""

from math import isfinite


def _validate_candles(candles):
    if not isinstance(candles, list) or len(candles) < 30:
        raise ValueError("Provide at least 30 candles.")

    cleaned = []
    for item in candles:
        try:
            candle = {
                key: float(item[key])
                for key in ("open", "high", "low", "close")
            }
        except (KeyError, TypeError, ValueError):
            raise ValueError("Each candle needs numeric open, high, low and close.")

        if not all(isfinite(v) for v in candle.values()):
            raise ValueError("Candle values must be finite.")

        if candle["high"] < max(candle["open"], candle["close"]):
            raise ValueError("Candle high is invalid.")
        if candle["low"] > min(candle["open"], candle["close"]):
            raise ValueError("Candle low is invalid.")
        if candle["low"] <= 0:
            raise ValueError("Candle prices must be positive.")

        cleaned.append(candle)

    return cleaned


def _ema(values, period):
    alpha = 2 / (period + 1)
    result = [values[0]]
    for value in values[1:]:
        result.append(alpha * value + (1 - alpha) * result[-1])
    return result


def _rsi(values, period=14):
    gains = []
    losses = []

    for i in range(1, len(values)):
        change = values[i] - values[i - 1]
        gains.append(max(change, 0))
        losses.append(max(-change, 0))

    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period

    for i in range(period, len(gains)):
        avg_gain = ((avg_gain * (period - 1)) + gains[i]) / period
        avg_loss = ((avg_loss * (period - 1)) + losses[i]) / period

    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def analyze_market(candles, market="unknown"):
    """Return an explainable research signal from historical candles."""
    data = _validate_candles(candles)
    closes = [c["close"] for c in data]

    fast = _ema(closes, 9)
    slow = _ema(closes, 21)
    rsi = _rsi(closes)

    latest = closes[-1]
    previous = closes[-2]

    bullish = fast[-1] > slow[-1]
    bearish = fast[-1] < slow[-1]
    rising = fast[-1] > fast[-4]
    falling = fast[-1] < fast[-4]

    score = 0
    reasons = []

    if bullish:
        score += 1
        reasons.append("9-period EMA is above 21-period EMA.")
    elif bearish:
        score -= 1
        reasons.append("9-period EMA is below 21-period EMA.")

    if rising:
        score += 1
        reasons.append("Fast EMA is rising.")
    elif falling:
        score -= 1
        reasons.append("Fast EMA is falling.")

    if latest > previous:
        score += 1
        reasons.append("Latest close is above the previous close.")
    elif latest < previous:
        score -= 1
        reasons.append("Latest close is below the previous close.")

    if 50 <= rsi <= 68:
        score += 1
        reasons.append("RSI supports positive momentum.")
    elif 32 <= rsi < 50:
        score -= 1
        reasons.append("RSI supports negative momentum.")
    elif rsi > 75:
        reasons.append("RSI is elevated; bullish conditions may be stretched.")
    elif rsi < 25:
        reasons.append("RSI is low; bearish conditions may be stretched.")

    if score >= 3:
        signal = "BUY"
    elif score <= -3:
        signal = "SELL"
    else:
        signal = "NEUTRAL"

    confidence = round(abs(score) / 4 * 100, 1)

    return {
        "market": market,
        "signal": signal,
        "evidence_score": score,
        "confidence_score": confidence,
        "latest_close": latest,
        "ema_9": round(fast[-1], 6),
        "ema_21": round(slow[-1], 6),
        "rsi_14": round(rsi, 2),
        "reasons": reasons,
        "execution_enabled": False,
        "disclaimer": "Research signal only; not a prediction or win probability."
    }


def backtest_ema(candles, starting_balance=10000, risk_fraction=0.01):
    """Educational EMA crossover test, entering at the next candle close.

    One position at a time. No leverage, spread or slippage model.
    """
    data = _validate_candles(candles)

    if starting_balance <= 0:
        raise ValueError("Starting balance must be positive.")
    if not 0 < risk_fraction <= 0.01:
        raise ValueError("Risk fraction must be greater than 0 and no more than 1%.")

    closes = [c["close"] for c in data]
    fast = _ema(closes, 9)
    slow = _ema(closes, 21)

    balance = float(starting_balance)
    trades = []
    position = None

    for i in range(22, len(data)):
        previous_side = "long" if fast[i - 1] > slow[i - 1] else "short"
        current_side = "long" if fast[i] > slow[i] else "short"

        if position and current_side != position["side"]:
            exit_price = closes[i]
            direction = 1 if position["side"] == "long" else -1
            pnl = position["risk_cash"] * (
                (exit_price - position["entry"]) / position["entry"]
            ) * direction * 100
            balance += pnl
            trades.append({
                "side": position["side"],
                "entry": position["entry"],
                "exit": exit_price,
                "pnl": round(pnl, 2)
            })
            position = None

        if position is None and current_side != previous_side:
            entry = closes[i]
            position = {
                "side": current_side,
                "entry": entry,
                "risk_cash": balance * risk_fraction
            }

    if position:
        exit_price = closes[-1]
        direction = 1 if position["side"] == "long" else -1
        pnl = position["risk_cash"] * (
            (exit_price - position["entry"]) / position["entry"]
        ) * direction * 100
        balance += pnl
        trades.append({
            "side": position["side"],
            "entry": position["entry"],
            "exit": exit_price,
            "pnl": round(pnl, 2)
        })

    wins = sum(1 for trade in trades if trade["pnl"] > 0)
    losses = sum(1 for trade in trades if trade["pnl"] <= 0)

    return {
        "strategy": "EMA 9/21 crossover",
        "starting_balance": round(starting_balance, 2),
        "ending_balance": round(balance, 2),
        "net_profit": round(balance - starting_balance, 2),
        "total_trades": len(trades),
        "wins": wins,
        "losses": losses,
        "win_rate_pct": round(wins / len(trades) * 100, 2) if trades else 0,
        "trades": trades,
        "execution_enabled": False,
        "limitations": [
            "Educational historical test, not proof of future performance.",
            "Does not model spread, slippage, financing or market impact.",
            "Not suitable for live trading without further validation."
        ]
    }
