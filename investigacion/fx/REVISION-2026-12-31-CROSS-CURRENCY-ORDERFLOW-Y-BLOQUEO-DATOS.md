# EUR/USD research review — 2026-12-31

## Decision

**0/2 strategies approved.** No new backtest was completed. No orders were sent and no merge was performed.

## Fresh GitHub and CI audit

PR #71 remains open, draft, and unmerged. Head branch:
`feature/agente-c-forex-eurusd-demo-20261117`
Head SHA: `8c6037dd0023b9699075d033ffe3912b7e21dab6`.

The pull-request workflow run `47001520227` (Agente C FX - backtest externo EURUSD BID/ASK, run 25) failed on 2026-12-03. The Python compilation and `tests/test_fx_agent.py` step passed (11 tests), but the Dukascopy download failed with HTTP 403 from `jetta.dukascopy.com`; the conversion, backtest and artifact steps were skipped. This is a provider-access failure, not a negative strategy result.

The separate security-test run `47001520272` succeeded. It is not a historical backtest.

## New academic line: cross-currency predictability from limit-order-book data

Petrova, Yana; Vilhelmsson, Anders; Nordén, Lars L. (2026), **Assessing cross-currency predictability in forex markets: Insights from limit order book data**, *International Journal of Forecasting*, 42(3), 937–953. DOI: 10.1016/j.ijforecast.2025.12.007. Published 1 July 2026.

Public abstract and metadata:
- https://pure.au.dk/portal/en/publications/assessing-cross-currency-predictability-in-forex-markets-insights/
- https://ideas.repec.org/a/eee/intfor/v42y2026i3p937-953.html

The study evaluates short-horizon forecasts from one minute to one hour using limit-order-book data, factor-augmented regressions, unsupervised/supervised principal components, LASSO and random forests. Its reported conclusion is deliberately mixed: overall predictability is low; cross-currency variables add limited information; some order-flow variables retain short-term predictive power.

This is not evidence of a profitable EUR/USD trading rule. Forecasting significance does not establish net expectancy, execution feasibility, or PF after bid/ask and fees.

### Two pre-registered research hypotheses (not approved strategies)

These are research designs only. They must not be fitted or evaluated until synchronized licensed LOB data and an independently executable cost model are available.

**H1 — EUR/USD own-book order-flow shock**
- Aggregate signed aggressive trade flow and best-level depth imbalance into non-overlapping 1-minute observations.
- Normalize each feature using only the preceding 60 completed trading sessions (robust median/MAD).
- At a completed minute, form a long signal only if both signed-flow and depth-imbalance z-scores are >= +2; short only if both are <= -2.
- Enter at the first executable quote after signal timestamp; close after 15 minutes or at a predeclared protective stop. Absolute maximum holding time 120 minutes.
- One open position maximum; no pyramiding, martingale or re-entry until flat.
- Compare against sign-flipped signals and session/volatility-matched randomized timestamps.

**H2 — cross-currency order-flow confirmation**
- Use a predeclared liquid set (EUR/USD, GBP/USD, USD/CHF, USD/JPY) and synchronized 1-minute signed order-flow innovations.
- Fit a one-factor PCA model on a rolling training window of 60 completed sessions only; use the EUR/USD-specific residual order-flow innovation as the signal.
- Long/short only when the residual z-score exceeds +2/-2 and the EUR/USD own-book imbalance has the same sign.
- Enter at the first executable quote; close after 30 minutes or at a predeclared protective stop; hard cap 120 minutes.
- Controls: permute cross-pair timestamps within session, invert residual sign, and compare with EUR/USD-only H1.
- PCA loadings and normalization must be estimated solely on the training window and frozen for each subsequent test block. No tuning on OOS.

The +2 threshold, 60-session window and holding periods above are fixed exploratory specifications, not empirically optimized values. If sample-size or data-quality gates fail, report failure to test rather than changing them.

## Data feasibility

The original PR's current historical workflow failed at the provider download stage with HTTP 403 (run above). The PR's existing Dukascopy data path therefore cannot currently be relied upon for a fresh run in GitHub Actions.

CME FX Tape+ public information confirms consolidated bid, offer, trade and mid data from four CLOBs, but the currently described historical availability begins 30 March 2026. That is insufficient by itself for multi-year interannual consistency and requires a commercial data entitlement:
- https://www.cmegroup.com/market-data/fx-tape-plus.html
- https://www.cmegroup.com/articles/2026/unifying-fx-markets-with-fx-tape-plus.html

Do not purchase data or claim access. A licensed multi-year LOB source and synchronized executable spot bid/ask quotes are missing.

## Reddit cross-check

A Reddit discussion dated 21 August 2026 describes a 15-minute EUR/USD strategy with a reported raw PF around 1.2 and 17,000 trades over 2012–2021, while the author explicitly worries that spreads, fees and slippage may consume the apparent edge:
https://www.reddit.com/r/Daytrading/comments/1vukn36

This is an anecdotal self-report, not independently verifiable evidence. It is useful as a warning that a raw PF near 1.2 with high turnover is not enough.

A second recent discussion (28 December 2026) reports broker-specific EUR/USD spread widening around the New York rollover:
https://www.reddit.com/r/Daytrading/comments/1yvw1ax/i_logged_my_prop_firms_spreads_every_15_minutes/

Treat that as a single user's observation, not a market-wide spread benchmark.

## Validation gate

Before either hypothesis can be promoted:
1. Obtain licensed, timestamp-synchronized multi-pair LOB and executable EUR/USD bid/ask history.
2. Verify timestamp ordering, venue coverage, quote staleness, crossed books, and missing intervals.
3. Run a frozen training/validation/test protocol; no OOS parameter changes.
4. Include commissions, variable spread, slippage and latency; report normal and doubled costs.
5. Run sign-flip, timestamp permutation and session/volatility-matched random controls.
6. Run rolling walk-forward and an independent provider replication.
7. Enforce elapsed holding time <=120 minutes; mark unexecutable-at-deadline observations invalid rather than silently extending them.
8. Require >=200 OOS trades per strategy, net expectancy >=+0.10R, PF >=1.20, interannual consistency, and survival under doubled costs.

## Final status

**0/2 approved.** No new backtest was run because the historical download is currently blocked by HTTP 403 and licensed multi-year LOB data is not available in the connected project. No profitability claim is made. No real-money trading, order submission, or merge.
