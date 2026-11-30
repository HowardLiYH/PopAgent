# ADR 001 — V2 boundary, timing and execution capabilities

Accepted for engineering on 2026-11-30; F02–F06. Namespace `trading_agents.v2`
imports neither legacy workflows nor pilot exchange clients. Python 3.11+; pinned
validation/test/format dependencies in `configs/v2/requirements.txt`.

Contracts use Pydantic 2 frozen strict models, frozen nested models and tuples.
`frozen=True` alone does not freeze dictionaries ([official documentation](https://docs.pydantic.dev/latest/concepts/models/#faux-immutability)); none is accepted as a market payload.
Input decimals must be strings or Decimal and finite. Research forecasts use finite
floats. All timestamps explicitly end in `_ms`: UTC Unix milliseconds, never
implicitly converted seconds or naive local datetimes. Ingestion must preserve
original source precision and label any estimated availability. Contract validation
is repeated at ingestion/aggregation boundaries; `model_construct` and unchecked
`model_copy(update=...)` are not supported ingestion APIs.

`event_ms <= available_ms <= received_ms`. Decisions see receipts strictly before
that clock; ties belong to the next clock. Replay sorts `(received_ms, event_ms,
source, event_id)`; duplicate IDs, including identical copies, are errors in fixture
loading. Streaming deduplication belongs at the journal boundary, with conflicting
content fatal. Completed bars must be timestamped at close, not open. Late observations
are never backdated. Historical downloads preserve actual receipt time; any modeled
historical latency belongs to a distinct estimated-availability exploratory dataset.

Primary target: `mark_return_4h = mark(t+4h)/mark(t)-1`; secondary one-hour mark return
and four-hour up probability (`return > 0`, zero is not up). Exact endpoint timestamps
are required. Missing endpoint means unavailable label, not interpolated return.
Labels are usable strictly after both endpoint receipts. Overlapping training labels
whose end or maturity touches validation/test start are purged. Event-risk and funding
cost targets cannot be mixed into return forecasts. Asset, target, units, horizon and
as-of must match before averaging. Prediction production must precede decision and
remain within declared validity.

Replay and shadow currently consume local receipts only. Every supported entry point
runs an offline audit guard denying Python socket operations, subprocesses and known
credential-file paths. No network transport, key loader, signer or order submitter is
implemented. Shadow means simulated research, not testnet trading. `test` is explicit
and rejected; no true enable flag exists. The guard is a trusted-code defense, not an
OS sandbox against hostile code/native extensions, and cannot erase ambient process
memory. A future public-data adapter needs separate tests/capabilities; Binance stays
permission-gated. No frozen pilot source/protocol was changed.

Stage 5 extension: `public_data.py` is a separate bounded acquisition adapter with explicit venue permission, fixed official HTTPS origin, GET-only endpoint/parameter whitelist, no credential/sign/order routes, redirect denial and request/response limits. Replay/shadow execution remains under the offline guard and consumes persisted observations. The user explicitly authorized Binance work on 2026-11-30; no old default permission is inferred from connectivity.
