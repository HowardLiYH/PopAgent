# V2 initial experiment protocol

Version 2026-11-30 / foundation-1. The master roadmap is a specification; this is the
initial runnable protocol boundary, not a claim that all scientific studies are frozen.

* Engineering: local immutable BTC fixtures, no trade and a precommitted price-only
  rule, exact Decimal reconciliation; no profitability threshold. Same manifest must
  produce identical decisions/fills/equity on two runs. No exchange access.
* Primary real forecast task: four-hour simple mark return, squared error against zero,
  full-feature Ridge, best training-selected fixed expert and equal/Hedge/fixed-share.
  MAE/direction are secondary. Financial endpoints are separate and require G1.
* Hyperparameters, loss clipping/scaling and chronological splits must be explicit
  in a validated config before evaluation. Purge overlapping labels at boundaries;
  train and gate updates use only matured outcomes. Score matched eligible forecasts;
  report full missingness/coverage separately. No post-inspection threshold changes.
* Uncertainty: paired blocks for dependent market observations; paired independent
  seeds for synthetic scenarios. Costs/latency and shared risk rules stay identical
  across model comparisons. No independent-sample intervals for overlapping labels.
* Confirmatory studies need a new sealed protocol, untouched eligible observations,
  declared effect threshold, sample/event counts and stopping rule. No eligible
  four-hour historical mark/oracle series is currently demonstrated in the local cache.
* Synthetic experiments will freeze generator families, seeds, delay, context/missing
  controls, metrics and acceptance checks in `M3_SYNTHETIC_PROTOCOL.md` before runs.
  Synthetic mechanism evidence never establishes market alpha.

Commands (from the V2 branch, Python 3.11+):

```sh
python -m pip install -r configs/v2/requirements.txt
python tools/v2/check.py
python -m trading_agents.v2 validate-config path/to/config.json
python -m trading_agents.v2 verify-manifest path/to/manifest.json --root path/to/run
```

Replay/shadow have no network/order transport. Binance is paused. The health-check
schedule was deleted; this work does not schedule jobs or change the collector.
