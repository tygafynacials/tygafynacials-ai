from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .agents import master_ai
from .paper_trading import SIMULATED_EQUITY, create_order, list_orders

app = FastAPI(title="TYGAFYNACIALS AI",
              description="Research-first trading intelligence; V1 is simulation-only.",
              version="0.1.0")
FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"

class PaperOrderRequest(BaseModel):
    symbol: str = Field(min_length=2, max_length=24,
                        pattern=r"^[A-Za-z0-9._/-]+$")
    side: str = Field(pattern=r"^(buy|sell)$")
    risk_amount: float = Field(gt=0, le=100)

@app.get("/api/health")
def health():
    return {"status": "ok", "mode": "simulation_only", "live_execution": False}

@app.get("/api/dashboard")
def dashboard():
    return {"product": "TYGAFYNACIALS AI", "mode": "PAPER TRADING",
            "balance": SIMULATED_EQUITY, "equity": SIMULATED_EQUITY,
            "available_margin": SIMULATED_EQUITY, "floating_pnl": 0.0,
            "open_positions": len(list_orders()), "daily_loss_pct": 0.0,
            "live_execution_enabled": False}

@app.get("/api/agents")
def agents():
    return master_ai.overview()

@app.get("/api/paper-trades")
def paper_trades():
    return {"items": list_orders(), "count": len(list_orders())}

@app.post("/api/paper-trades", status_code=201)
def add_paper_trade(request: PaperOrderRequest):
    try:
        return create_order(request.symbol, request.side, request.risk_amount)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

if FRONTEND_DIR.exists():
    app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
    @app.get("/", include_in_schema=False)
    def dashboard_page():
        return FileResponse(FRONTEND_DIR / "index.html")

# TYGAFYNACIALS AI - Intelligence API
from .intelligence import analyze_market, backtest_ema


class MarketAnalysisRequest(BaseModel):
    market: str = "unknown"
    candles: list[dict[str, float]]


class BacktestRequest(BaseModel):
    candles: list[dict[str, float]]
    starting_balance: float = 10000
    risk_fraction: float = 0.01


@app.post("/api/intelligence/analyze")
def intelligence_analyze(request: MarketAnalysisRequest):
    try:
        return analyze_market(request.candles, request.market)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.post("/api/intelligence/backtest")
def intelligence_backtest(request: BacktestRequest):
    try:
        return backtest_ema(
            request.candles,
            request.starting_balance,
            request.risk_fraction
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

