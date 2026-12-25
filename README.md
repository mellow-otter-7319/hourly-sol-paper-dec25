# hourly-sol-paper-dec25

[![make.fun](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)
[![rank](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/mellow-otter-7319/hourly-sol-paper-dec25/rank.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc/mellow-otter-7319/hourly-sol-paper-dec25/reward.svg)](https://make.fun/bounty/u-luna-dev-hourly-sol-usdc-paper-ec0ccdcc)

Cross-sectional relative-strength rotation bot for hourly bars (`agent-fun/bars-replay/v1`, long only): ranks the universe every 12 bars by 24-bar return minus half its volatility, holds the top names only while absolute momentum is positive, 22%-of-equity clips inside the 25% weight cap, hard stop / take-profit / rank-exit, cash when nothing is rising.

Dev grade-local (process driver): net PnL -77.77 USDC (-0.78%), 12 trades (guardrail: 8, +50% margin), max drawdown 1.23% (guardrail: 25%).

Paper trading only: no real funds, no keys, no network. Deterministic,
offline, Python standard library only.

## Run it

```sh
python3 main.py
```

The bot speaks the competition's line protocol on stdin/stdout
(hello, then one batch at a time, one reply per batch).
