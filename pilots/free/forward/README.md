# Frozen forward paper test

The rule is the unchanged equal mean of three forecasts, tested separately on BTC, ETH and SOL, with price-only, 0.5 long and zero-yield cash comparators. Each account starts flat with $10,000 of simulated equity. Monthly coefficient refitting follows the original fixed recipe; model settings are not tuned.

The fixed calendar starts **November 30, 2026 at 08:00 UTC (03:00 New York)** and ends 180 days later. All results before that start are historical or engineering fixtures, never forward performance. Delayed activation does not reset the calendar. See `protocol.json` for the immutable scientific and operating rules.

Stages are published separately: (1) this protocol, (2) runner and deterministic validation, (3) initialization, live-access smoke check, audit exports and recurring local run setup. Raw observations and SQLite state stay local. Compact checkpoints, predictions and simulated-trade exports can be published without raw market dumps.

**Access issue known before starting:** Binance's official futures endpoint returns HTTP 451 from this environment. Historical ZIPs can seed training but cannot replace current model inputs. The test must remain explicitly blocked until the same official feed is legitimately accessible. No prediction, fill, positive coverage or live-performance claim is inferred from a failed request.

Public API reference: [Binance futures market data](https://developers.binance.com/en/docs/catalog/core-trading-derivatives-trading-usd-s-m-futures/api/rest-api/market-data). The runner uses public GET endpoints only, requires no credentials and cannot submit exchange orders. Forward fills use a newly observed midpoint plus the fixed trading-cost assumption; they are simulation proxies, not executable fills or historical candle-open fills.

## Running the frozen implementation

Use Python 3.11+ with the parent `pilots/free/requirements.txt`. In this checkout the verified interpreter is `/usr/local/bin/python3`. From the repository root:

```sh
# The published lock already exists; do not regenerate it to accept code changes.
python pilots/free/forward/paper.py init
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python pilots/free/forward/paper.py once
python pilots/free/forward/paper.py verify
python pilots/free/forward/paper.py status
```

Initialization verifies the existing free-archive manifest, creates nine local seed parquet files, fits the current month's coefficients when eligible history is complete, and records twelve flat paper accounts. It is idempotent. To reproduce from a clean checkout, first run the downloader in `pilots/free/equal_robustness/README.md`; compare the frozen archive hashes before initialization.

The scheduled command runs hourly at minute 1. Decisions occur only at 00/04/08/12/16/20 UTC, with a five-minute grace window. Other hourly calls update observations and valuations. A delayed scheduler, sleeping computer, blocked feed, missing candle, unavailable funding event or stale quote cannot generate a backdated trade. Existing inventory remains held during an outage; it is not silently flattened. When data return, actual funding events and price changes are applied to that held quantity before a new fill. A ledger failure or nonpositive equity permanently halts the runner for review, without resetting the account.

`source_lock.json` pins the protocol, implementation and imported historical model/ledger sources. Every run rejects changes. Monthly coefficients are recorded once and reused; changing the fitting recipe is a new experiment. The initialized state also pins the seed manifest and source lock. Do not delete state to erase a loss or restart the calendar.

Local `state/paper.sqlite` uses transactions, unique event IDs and a SHA-256 chain. It separates the committed forecast from the later fill transaction and checks original response bytes. Compact exports are `results/predictions.csv`, `results/simulated_trades.csv`, `results/status.json` and bounded UTC daily journals under `results/daily/`. The daily journals also contain funding, equity, fit, missing-decision and HTTP receipt records. Raw response bodies and historical data stay ignored. Hash chains detect corruption; externally published checkpoint roots add evidence that earlier records were not replaced. They are not independent exchange attestations.

Run deterministic engineering tests with:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -m unittest discover -s pilots/free/forward -p 'test_*.py' -v
```

Fixtures are isolated in temporary directories and are never mixed with the real forward journal. Successful fixture fills establish software behavior, not live API accessibility or trading performance. A real HTTP 451 remains a blocked run with zero generated predictions/fills.

## Initialized status and scheduling

Setup on November 30, 2026 initialized all twelve accounts flat and prepared three November monthly fits from the verified historical seed. **The live test is blocked by HTTP 451; zero forward predictions and zero simulated trades exist at setup.** Read [the setup report](results/SETUP_REPORT.md), [current status](results/status.json) and [operations manifest](results/operations_manifest.json).

The active Codex automation `Frozen PopAgent paper test` runs hourly at minute 1. It publishes compact audit checkpoints once per UTC day and when the first actual prediction is recorded. It keeps the fixed source lock and paper state, records blocked/missed runs, and does not choose a different data source. Runs depend on local computer/Codex availability; missed decisions count against the frozen coverage requirement. Scheduled app runs consume Codex app capacity, but no external paid data or cloud service is provisioned.

This Python installation requires the existing system certificate bundle for HTTPS. Its scheduled command is:

```sh
SSL_CERT_FILE=/etc/ssl/cert.pem OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /usr/local/bin/python3 pilots/free/forward/paper.py once
```

TLS verification stays enabled. The initial certificate failure and subsequent verified HTTP 451 response are both preserved in the audit journal. A source-code change was not needed to select the system CA bundle.

Published stages: [frozen protocol](https://github.com/HowardLiYH/PopAgent/commit/2212cb68958e346153745a693397a1466481bc1f), [runner, source lock and 28 passing tests](https://github.com/HowardLiYH/PopAgent/commit/492c8bc1111a8d04df8866499e3e8583b9c0d265), followed by initialization, live-check evidence and scheduling in [draft PR #4](https://github.com/HowardLiYH/PopAgent/pull/4).
