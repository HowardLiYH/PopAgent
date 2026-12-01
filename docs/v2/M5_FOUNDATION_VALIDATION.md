# M5 foundation validation — Stage 11

The fixed-version competence memory and reversible six-expert archive are
implemented and pass six new tests; the complete offline suite passes **87 tests**.
This is implementation evidence. Primary M5 seeds have not been evaluated and G5
remains inconclusive. No component is enabled in the frozen pilots.

Memory records only actually observed, mature forecasts, verifies the supplied
loss against the forecast/outcome, rejects duplicate/version/target mismatches,
and shrinks local decayed estimates toward global estimates. Tests independently
check weighted moments, effective counts, cold starts and missing forecasts.
Archive tests check deterministic controls, three-active/one-shadow budgets,
immutable checkpoint identity and dormancy/reactivation. Shadow forecasts have
zero current prediction weight but can receive feedback after maturity.

Forecast contracts additionally reject production at or after the target horizon
ends. [Compatibility revalidation](../../artifacts/v2/m5-foundation-001/prior_forecast_validation.json)
parsed all 15,246 typed forecasts in 48 prior financial logs with that guard; no
previous financial result changed. The original pilot source locks remain intact.

[Operational checkpoint](../../artifacts/v2/operations-20261130-2120/checkpoint.json):
the manual Binance refresh succeeded at 21:20 UTC, recording 4,572 observations,
128 journal events, four missed decisions and no predictions/fills. The existing
hourly automation is configured ACTIVE; automatic execution after resumption has
not yet been verified. Missed windows were preserved. The existing Hyperliquid
collector was collecting; raw trade counts do not certify usable flow hours.

Cost: $0; no new network calls for the component tests, services or orders.
Next: implement the predeclared routing, parameter-retention and transfer runners,
validate on development seeds, publish before evaluating the fresh primary seeds.
