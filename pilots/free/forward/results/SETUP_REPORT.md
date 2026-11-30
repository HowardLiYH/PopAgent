# Forward paper test: initialized and scheduled, live data blocked

The frozen implementation, verified training seed, twelve flat paper accounts, audit logs and hourly automation are installed. **No real forward prediction or simulated trade has been generated.** The official Binance live endpoint returns HTTP 451 from this environment, and the runner correctly records the run as blocked.

## Fixed experiment

- Assets: BTCUSDT, ETHUSDT and SOLUSDT, evaluated separately.
- Accounts for each asset: equal mean of three forecasts, price-only, 0.5 long and zero-yield cash. Each begins with $10,000 of simulated equity and zero inventory.
- Model: unchanged features, ridge penalty 100, minimum 5,000 training rows, monthly expanding fits with strictly matured four-hour labels, original train-only preprocessing, two-row feature delay, risk coefficient 5, 0.5 target cap and six-basis-point per-side cost.
- Calendar: November 30, 2026 at 08:00 UTC through May 29, 2027 at 08:00 UTC. This is 03:00 New York at the start and 04:00 New York at the end, because daylight saving time changes during the test.
- Decisions: 00/04/08/12/16/20 UTC, with five minutes of grace. The calendar is not restarted if activation is delayed. Missed slots remain missed.
- Evaluation: the preregistered 180-day comparisons require at least 95% decision coverage plus complete accounting and daily equity coverage. Operational checks do not trigger model changes or early efficacy claims.

The model recipe is fixed; monthly learned coefficients update only by that recipe. The November warm starts use the verified historical archive ending in October, and are labeled historical training, not forward predictions. Raw inputs and the nine seed parquet files remain local; published hashes identify them.

## What is logged

`predictions.csv` records each asset's three component forecasts and equal forecast, the committed timestamp, fitting record and prediction hash. `simulated_trades.csv` records actual observation-time simulated fills, targets, signed quantity changes, price/mark, costs and the originating prediction hash. Both currently contain headers only.

The UTC daily journals include initialization, fits, HTTP receipt hashes, funding cash flows, account valuations, decisions and missed-slot records. The local SQLite journal commits a forecast before a later request for the fill quote. Funding and fills are idempotent across retries; a single transaction updates the related states. Existing holdings are retained during outages and are not assigned fictitious flat positions or zero returns.

Forward fills use a fresh post-prediction midpoint and the fixed 6 bp cost assumption. They do not reuse a past candle's opening price. This is a necessary observation-time execution convention, explicitly frozen before the run; it does not establish exact equivalence with historical bar execution or actual exchange fills.

The source/protocol lock, source hashes, seed hashes and initial journal checkpoint are published. Local hash chains detect altered records; GitHub checkpoints provide additional evidence against replacing earlier local history. These records are not independent exchange attestations.

## Validation and live access

**28 deterministic tests pass:** nine original accounting/model tests, six cross-asset tests and thirteen forward-runner tests. They cover exact agreement with the original ridge calculation, past-only fitting, a complete public-schema fixture run, forecast-before-fill ordering, crash recovery, duplicate prevention, funding on held inventory, stale/expired quote rejection, missing/unclosed bars, source-lock changes, journal corruption and blocked network access. Fixture outputs live only in temporary directories.

The first real Python request exposed a local certificate-bundle configuration issue. Selecting the existing system CA bundle fixed certificate validation without disabling TLS or changing frozen source code. The subsequent real request returned HTTP 451. Both observations remain in the journal. No proxy, alternate-host workaround, venue substitution or stale historical input was used.

The recorded setup state is twelve accounts at $10,000 and zero quantity, three historical monthly fits, zero forward observation records, zero prediction batches and zero simulated fills. A zero P&L is not a successful performance result: the live test has not acquired usable data.

## Recurring operation and publication

The active automation `Frozen PopAgent paper test` runs the frozen command hourly at minute 1 and publishes compact results once per UTC day, plus the first real prediction. The runner alone decides whether a four-hour decision is timely. The automation preserves balances, parameters, timestamps, misses and the fixed end date. It pauses after the final recorded close. It must not erase the record or extend the calendar to wait for a better result.

Local computer/Codex availability affects coverage. Recurring runs use Codex app capacity; no paid data/API or cloud compute service was provisioned. External provider spend at setup is **$0**. Live collection remains dependent on legitimate availability of the same official feed; the current environment does not provide it.

See [the protocol and operating instructions](../README.md), [current machine-readable status](status.json), [operations evidence](operations_manifest.json) and [test output](implementation_validation.json). The test is ready operationally, with its provider-access limitation explicit.
