# EUR/USD research review — 2026-12-30

## Decision
Status remains **0/2 approved strategies**. No new backtest was run in this review. No orders were sent and no merge was performed.

## Repository audit (read from GitHub)
Reviewed:
- `src/tradinglab/fx/research2.py` (blob SHA `d44793fc1988e1ff19cf61fc0f08d06e2933825b`)
- `tests/test_fx_research2.py` (blob SHA `791b9a69fc465dafbf3f5a13a46384ef8d28c677`)
- `investigacion/fx/INFORME-2026-11-17-6-ANOS.md` (blob SHA `c622a9197d84437e7adbd72323438450f1ea4a62`)

### Correction to prior audit statements
The current source on `research/fx-execution-costs-verified-20261223` does apply `cost_multiplier` to spread in entry, gap exit, time exit, and intrabar stop/target calculations. The 120-minute branch is:
`spread[k]*cost_multiplier*PIP/2`.
Therefore the previous review's claim that this branch still left the time-exit spread unmultiplied was incorrect.

The dedicated synthetic test computes the expected 1.05-pip incremental cost from 0.5 pip additional round-trip spread, 0.30 pip additional slippage, and 0.25 pip additional commission. This is a software invariant, not evidence of strategy profitability.

A remaining issue is the generic test `test_cost_sensitivity_always_no_better`: `len(normal[name]) >= 0` is vacuous. It does not independently verify every execution route or price. The dedicated time-exit test does not cover gap, stop, or target execution separately.

### 120-minute guarantee
The simulator's time exit occurs at `start+24` M5 bars, but if a data gap occurs, the current loop closes at the next available bar and can exceed 120 elapsed minutes. This violates the strict maximum-duration requirement. A robust fix must define a policy for missing executable quotes at the deadline (e.g. mark the sample invalid and report it, rather than silently closing late) and test it.

## New research reviewed
Hongyu Zhu and Ryuichi Yamamoto, **Hybrid High-Frequency Technical Trading with Order Book Information in FX Markets**, SSRN, posted 20 Aug 2026:
https://papers.ssrn.com/sol3/Delivery.cfm/Delivery.cfm?abstractid=7314737

The abstract reports that order-flow/order-book hybrids improved pre-cost performance and survived data-snooping corrections, but their apparent profitability became illusory once transaction costs were included. This is negative evidence against assuming that richer order-book signals automatically produce an executable edge. It does not provide a ready-to-use strategy meeting our criteria.

CME FX Tape+ public product information:
https://www.cmegroup.com/market-data/fx-tape-plus.html
https://www.cmegroup.com/articles/2026/unifying-fx-markets-with-fx-tape-plus.html

The public DataMine catalog currently describes history from 30 Mar 2026 through 18 Dec 2026 and lists a one-time custom historical price of USD 11,250, with monthly subscription pricing also displayed. This is too short for six-year consistency and materially expensive; access/licensing and a longer independent history remain unresolved. The product aggregates four CLOB sources, which could support future microstructure research, but it does not solve the validation-horizon problem.

## Reddit observation
A Reddit post dated 28 Dec 2026 describes two months of 15-minute spread observations and reports a sharp widening around the daily NY rollover, including a reported median near 3.6 pips around 17:30 NY:
https://www.reddit.com/r/Daytrading/comments/1yvw1ax/i_logged_my_prop_firms_spreads_every_15_minutes/

This is an individual trader's broker-specific observation, not independently verified market data. It motivates explicit broker/feed-specific rollover exclusions and spread-distribution reporting, not a directional strategy.

## Data and validation gate
No new historical BID/ASK backtest, walk-forward, random-control experiment, or independent replication was executed. No CME/spot synchronized data was obtained. No pytest or GitHub Actions run was executed in this review.

Before any candidate is promoted:
1. Add separate execution-price tests for entry, gap, stop, target, and time exit at 1x and 2x costs.
2. Enforce elapsed-time <=120 minutes even when bars are missing; report unexecutable-at-deadline cases rather than silently extending them.
3. Run CI and preserve logs/artifacts.
4. Use untouched chronological OOS data, random/permuted controls, walk-forward, normal and doubled costs.
5. Require >=200 OOS trades per strategy, net expectancy >=+0.10R, PF >=1.20, positive/consistent yearly results, and independent replication.

## Final status
**0/2 strategies approved.** No profitability claim is made. No real-money trading, order submission, or merge.
