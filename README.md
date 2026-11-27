# Autonomous Meme Trading Desk (6 Agents)

Fully autonomous Solana + Base meme coin desk.  
No Grok Bot required. Runs on GitHub Actions (free) or any cron/VPS.

**Starting capital for this experiment: $10**  
**Max position size while small: 25% of equity** (drop to 5-8% after profit)

## Agents
1. **Scout** – finds new/high-momentum meme pairs (Sol primary, Base secondary)
2. **Audit / Rug Gate** – hard technical filters (mint, LP, holders, deployer, honeypot)
3. **Analyst / Scorer** – narrative + momentum score (min 6.5 to pass)
4. **Risk / Sizer** – 25% equity max, max concurrent positions
5. **Executor** – outputs clear EXECUTE tickets + paper fills
6. **Logger / Judge** – full decision log + equity tracking

One “no” from any agent kills the trade.

## Quick Start

### 1. Paper mode (recommended first)
```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/run_cycle.py
```

### 2. Run automatically every hour (GitHub Actions)
1. Go to the **Actions** tab → enable workflows
2. The hourly workflow will start running on its own

### 3. Config
Edit `config/settings.yaml`:
- starting_equity
- max_position_pct (currently 0.25)
- max_open_positions
- chains (sol, base)

## Live trading
Paper only by default.  
To go live later you will need your own wallet + signing method (Jupiter API, Telegram bot, or simple script).  
**Never put private keys in this repo.**

## Safety
- Separate wallets only
- Start small ($10)
- Review the first few logs before increasing size
- This is high-risk experimental software. You can lose everything.

## Structure
```
agents/          # one file per agent role
config/          # settings.yaml
ledger/          # paper equity + trades
scripts/         # run_cycle.py, etc.
.github/workflows/  # hourly.yml
```
