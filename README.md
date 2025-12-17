# Iberia Predict – Teaching Prototype (Spain/EU sandbox framing)

Polymarket-style prediction market built for a university project. Everything runs locally with fake tokens, simulated KYC, and an internal pricing engine. Designed to discuss CNMV / EU fintech sandbox considerations — **not production or compliance-ready**.

## Project layout

```
backend/    # Flask API with LMSR-style pricing, KYC mock, ESG scoring
frontend/   # Next.js (TypeScript, App Router) UI with MetaMask connect
```

## Backend (Flask)

### Setup
```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp env.example .env   # optional, env vars are already defaulted
python app.py         # runs on http://localhost:5000
```

Key env vars:
- `DATABASE_PATH=./data.db`
- `INITIAL_FAKE_BALANCE=1000`
- `ALLOWED_ORIGINS=*`
- `BONDING_LIQUIDITY=12.0`

### API highlights
- `POST /api/auth/bootstrap` – create user on first wallet login, credit fake tokens.
- `GET/POST /api/markets/` – list/create markets.
- `GET /api/markets/<id>` – market detail + prices.
- `POST /api/markets/<id>/buy` – buy YES/NO shares (fake balance debited).
- `POST /api/markets/<id>/resolve` – resolve outcome, distribute payouts.
- `GET /api/users/<address>/positions` – positions + PnL snapshot.
- `POST /api/kyc/submit`, `GET /api/kyc/status` – mock AI KYC flow.

LMSR-style pricing lives in `pricing_service.py`. ESG scores are deterministic placeholders in `esg.py`. KYC is simulated in `kyc.py`.

## Frontend (Next.js / TypeScript)

### Setup
```bash
cd frontend
npm install
cp env.example .env.local   # or set NEXT_PUBLIC_API_BASE_URL
npm run dev                 # http://localhost:3000
```

Pages (App Router):
- `/` Landing: Spanish/EU sandbox note + connect CTA.
- `/dashboard` Markets list with ESG filter.
- `/markets/[id]` Detail, prices, order form, position/PnL.
- `/profile` Balance, positions, simulated AI KYC upload.
- `/admin` Create markets, resolve, trigger payouts.

MetaMask is used only for wallet address auth — **no real transactions**. The address is passed to the backend which simulates balances and trades.

## Demo script (suggested classroom flow)
1. Open `/` and connect MetaMask (no signing needed beyond account access).
2. Backend auto-credits 1,000 demo tokens on first connect.
3. Go to `/dashboard`, pick a market, open it.
4. Place a YES order, then a NO order to show both sides.
5. Check `/profile` to see positions and fake PnL.
6. In `/admin`, resolve the market (YES or NO). Payouts distribute instantly.
7. Refresh `/profile` to see updated balances.

## Spain / EU context (educational only)
- Inspired by setups that would need CNMV awareness and could live in an EU fintech sandbox.
- All funds, KYC, and ESG signals are simulated; not suitable for real compliance or production.
- No claims of regulatory approval or readiness.

## Seed data
The backend seeds three markets (politics, sports, crypto) on first run. Edit `models.py:seed_markets` to customize.

