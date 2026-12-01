# TYGAFYNACIALS AI
**Your Capital. Our Intelligence. The Future of Trading.**

Research-first, multi-market AI trading intelligence platform. Foundation V1 includes a responsive investor dashboard, FastAPI backend, specialist-agent scaffolding, risk checks and in-memory paper trading.

> **Simulation only:** V1 does not connect to brokers, accept deposits, hold client funds or place live trades. Never commit broker credentials or API keys.

## Run locally (Python 3.11+)
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs

## Structure
- `frontend/` — responsive black-and-gold dashboard
- `backend/app/main.py` — FastAPI endpoints
- `backend/app/agents.py` — Master AI and market-specialist scaffolding
- `backend/app/risk.py` — paper-order risk guardrails
- `backend/app/paper_trading.py` — in-memory paper trade simulator

Strategies must pass realistic backtests, out-of-sample validation and paper-trading evaluation before any live deployment. No win rate or return is guaranteed.
