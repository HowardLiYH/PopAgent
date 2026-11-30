# M2 cached-mark exploratory protocol v1

Frozen 2026-11-30 before this V2 comparison. ID `v2-cached-marks-exploratory-001`.
Uses ONLY existing local seed Parquet files; no Binance connections. These periods
were already available to earlier pilot research and are **not untouched confirmation**.
Original forward candidate/protocol/source lock, parameters and journals stay unchanged.

Assets BTC/ETH/SOL, independently scored; no joint portfolio claim. Training through
2023-12-31, validation 2024, exploratory test 2025-01-01–2026-10-31, reported separately
for 2025 and 2026. Purge labels ending at/after each cutoff. No new hyperparameter
search: Ridge alpha=100, fixed-share eta=0.8/share=0.02 and other gate parameters from
M3. Base models fit once on training and remain frozen; adaptation is only in gates.
No reuse of 2025/2026 outcomes for model fitting or feature scaling.

Origin is the close of an hourly mark bar, decision at origin+5 minutes (assumed bar
publication delay, not observed historical availability). Target is the mark close
four hours later divided by origin close minus one. Four-hour decision cadence.
Funding is lagged one hour beyond the recorded settlement timestamp, normalized by
its supplied interval, expires after 12 hours and never zero-filled. Price features:
1h/4h/24h mark returns, rolling 24h volatility, log trade volume. Perp features add
lagged funding per hour and mark/trade basis. Feature standardization, clipping and
all model coefficients use training only. Missing OI and L2 remain absent.

Four experts in two domains: price Ridge; training-calibrated 24h momentum linear
regression; combined price/perp Ridge; funding-bucket conditional return means with
five training quantile bins. Full-feature Ridge is both A1 and a single-model baseline.
A0/A1 compare the same Ridge class on identical available rows. A2 is deferred here.
Equal/Hedge/fixed-share/rolling/discounted/contextual gates use the same experts and
matured labels. Training-best fixed is selected on training predictions, explicitly
optimistic/in-sample selection; validation-selected best is reported separately if used.

Primary: paired MSE relative to zero, price Ridge and equal on matched rows. Secondary
MAE, sign accuracy, coverage and per-year results. 2,000 paired stationary/circular
bootstrap draws in 42-decision blocks (7 days); descriptive 95% intervals. Serial
correlation and multiple exploratory comparisons prevent confirmatory promotion.
No financial performance inference from mark-close forecasts without validated
settlement references and a separately declared execution simulation. Frozen future
shadow/untouched research gates remain open. No parameter changes after inspection.

## Timing erratum before further execution

The strict-before implementation requires production after feature publication. Revision r3 places the decision one millisecond after the assumed five-minute publication and production at publication. r2 produced the forecast one millisecond before that modeled availability. This also makes four-hour labels mature before the next decision instead of waiting another four hours. Correctness fix only: all dates, experts, model parameters, loss scales and comparison rules remain unchanged. Earlier r2 artifacts remain published but are superseded for causal acceptance. No efficacy promotion is made from either run.

## Reserved final window

[Reservation](../../configs/v2/experiments/confirmation_reservation.json): 2027-01-01
through 2027-03-31 inclusive, disabled and reserved for a separately frozen final
candidate/protocol. No efficacy inspection or tuning on that window. If the final
candidate and stopping/sample rules are not frozen before it begins, invalidate it
and reserve a fresh future window. This is a reservation, not an active confirmatory
experiment and not a change to the original 180-day forward pilot.
