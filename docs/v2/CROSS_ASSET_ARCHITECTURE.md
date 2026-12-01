# XA3 — instrument-aware architecture, design only

**No runtime module is added or changed.** This plan follows the actual
[catalog](CROSS_ASSET_UNIVERSE.md) and [data audit](CROSS_ASSET_DATA_FEASIBILITY.md).
The five-reference bar sample supports schema design, not execution fidelity.
Implement only after separate scope approval and instrument-specific prerequisites.

## Reconfirmed code boundaries

| Existing module | Actual supported behavior | Additive design requirement |
|---|---|---|
| [contracts.py](../../trading_agents/v2/contracts.py) | Generic `InstrumentKey`; separate versioned metadata; linear/option/synthetic type; fixed tick/step; event ≤ availability ≤ receipt | Explicit namespace/economic reference, effective rule version, price-dependent grid, process-complete clock and nonprice event types |
| [joint.py](../../trading_agents/v2/joint.py) | Exactly three distinct instruments, same quote/settlement currency, USDT default; supplied-rule cross 1x envelope | Separate N-instrument coordinator, account map and no presumed cross-account collateral netting |
| [portfolio.py](../../trading_agents/v2/portfolio.py) | Exact three-asset grid; past-only complete-case covariance; zero-vector fallback | Preserve reference; new solver status must not become an unconditional flatten instruction |
| [ledger.py](../../trading_agents/v2/ledger.py) | Same-settlement linear perp accounting, signed funding, idempotent journal; HL oracle funding guard already exists | Versioned corporate actions/multipliers and account routing; do not claim the oracle guard is missing |
| [execution.py](../../trading_agents/v2/execution.py) | Independent risk, pending reserves, rounded targets, simulated print-participation fills | Per-instrument grids/sessions and account reservation; no queue-depth or exchange liquidation fidelity claim |
| [replay.py](../../trading_agents/v2/replay.py) | Single-instrument serial receipt/decision/later-print replay; current expert target is mark-return | Separate replay driver for N accounts, event classes and risk targets |
| [timing.py](../../trading_agents/v2/timing.py) | Strict-before visibility, explicit return/up targets, mature-only feedback and overlap purge | Separate trade-variance target registry and clocks; do not relabel trade bars as mark contexts |
| [guards.py](../../trading_agents/v2/guards.py) | Offline trusted-code guard; testnet/network/signing disabled | Preserve capability boundary; adapters in this design read approved local evidence only |

## Proposed module contracts

Names below are proposed files under a separate future `trading_agents/v2/cross_asset/`
package, not files that exist today. Old imports, schemas and frozen replays stay fixed.

| Proposed module | Inputs → output | Required rejection |
|---|---|---|
| `identity.py` / `spec_registry.py` | Namespaced native ID + metadata version → exact units, multiplier, quote/settlement, grid, effective/available bounds | Alias collision, unknown unit, unannounced version, prelisting/reused identifier |
| `source_adapter.py` | Hashed licensed raw object + source schema → immutable typed event | Missing source clock/permission, ambiguous time unit, revised object silently replacing old one |
| `sessions.py` / `reference.py` | Versioned reference calendar + update clocks → session, reference age, oracle/mark basis | Unversioned calendar, stale reference labeled fresh, unknown reopen/halt |
| `actions.py` / `funding.py` | Explicit venue notice + account position at effective event → quantity/entry transformation or signed cash flow | Underlying action substituted for contract action; funding reference/type/interval missing |
| `accounts.py` / `valuation.py` | Separate account journals + fresh currency conversion → aggregate reporting view | Shared collateral inferred from reporting arithmetic, stale FX on affected new risk |
| `risk_admission.py` | Target proposal + all account versions + pending reserves → immutable per-account decisions | Stale version, unknown position/order, unavailable rule, any account or portfolio limit failure |
| `replay_coordinator.py` | Totally ordered eligible events → deterministic account journals, mature labels, audit log | Unreconciled restart, conflicting duplicate or incomplete batch state |

```mermaid
flowchart LR
    Raw["Approved local native evidence"] --> Identity["Namespace + effective spec version"]
    Rules["Session / oracle / action rules"] --> Identity
    Identity --> Clocks["Availability + receipt + processing cutoff"]
    Clocks --> Features["Target-specific causal features"]
    Features --> Forecast["Compatible forecast / risk estimate"]
    Forecast --> Allocate["Portfolio proposal"]
    Allocate --> Admit["Independent per-account + aggregate risk"]
    Admit --> Sim["Simulated execution"]
    Sim --> Journals["Separate immutable account journals"]
    Journals --> View["Fresh-FX reporting view"]
```

An asset is an economic object; an instrument is a venue/deployer contract on a
reference; an account is an actual collateral boundary. A content hash is not an
economic effective date. Store every one separately. Existing `underlying` strings
and generic USDT/USD names cannot encode all those meanings safely.

## Sessions, actions and availability

`ReferenceState` includes reference identity/version, economic update time, receipt,
age, trading session, source status and stale flag. `PerpMarketState` separately
records whether the derivative itself admits orders. A closed reference can coexist
with active perp trading and an exchange-defined synthetic index; neither is a new
underlying cash-market observation.

Event clocks require original/source availability evidence or an explicitly labeled
simulation assumption, plus processing completion. Known future calendars/notices
are a special case: announcement availability may precede an action's effective time.
Do **not** force such a notice into the existing observation clock's event≤availability
validator. A separate `ScheduledRuleNotice(announced_at, received_at, effective_at)`
becomes visible at receipt and applies only at its effective time. Market observations
and revisions retain their own clocks. Corrections append versions; they do not mutate
past feature snapshots or already-issued decisions.

Splits may transform contract quantity/entry, or use another venue treatment; select
only a verified event notice. Cash dividends can produce special funding for the
observed Binance family; they are not an automatic shareholder entitlement. Distinguish
ordinary and special funding IDs even at the same timestamp; ordinary-then-special
ordering follows the effective contract specification. Commodity reference rolls
change reference mapping; they do not create a cash transfer unless the contract says
so. Halts/settlement and namespace reuse need terminal-state/version boundaries.

## Account boundaries and independent admission

```mermaid
flowchart TB
    Proposal["Global exposure proposal"] --> Global["Aggregate gross / sector / stress checks"]
    Global --> B["Binance account: USDT reserves + pending orders"]
    Global --> H["Hyperliquid native account: USDC reserves"]
    Global --> X["XYZ account boundary: documented margin mode"]
    B --> BL["Binance journal"]
    H --> HL["Native journal"]
    X --> XL["XYZ journal"]
    BL --> Reporting["Reporting valuation using fresh FX"]
    HL --> Reporting
    XL --> Reporting
```

The boxes describe conservative simulation boundaries. Documented future account
unification may alter a boundary only through explicit support and fixtures; no
private account mode was queried here. One process owns writes. Global reservation
uses expected account-version vectors and deterministic ordering, then durable
per-account intents. Cross-venue fills are not atomic: preserve partial execution,
reserves and residual exposure after failure. Never claim a distributed transaction.

For account j, usable collateral is that account's eligible balance after haircuts,
existing exposure, pending worst-case fills and fee/funding buffers. An aggregate
USD view cannot pay another account's margin. Missing/stale FX blocks affected new
risk and marks reporting incomplete. Reduce-only action still needs reliable
positions, valid instrument rules and execution authorization; uncertainty is not
permission for blind flattening. Rejections write reasons, not fills or released
collateral. Margin/liquidation remains a supplied-rule approximation until verified.

## Golden fixtures to implement later

These are **independent synthetic expected values**, not evidence that future code
already passes them. Prices/currencies are fixture inputs, not observations.

| Fixture | Inputs and independently calculable expected result |
|---|---|
| Different funding clocks/signs/references | At 01:00 HL q=−3, oracle=50, rate=−0.002: cash change = −q×oracle×rate = −0.30. At 08:00 Binance q=2, settlement mark=100, rate=0.01: −2.00. Apply only the supplied events, not interpolated rates. |
| Funding reference mismatch | Same HL event with mark=55 still settles −0.30 from oracle=50; substituting mark would incorrectly produce −0.33 and must fail. |
| Namespace collision | `native:BTC`, `xyz:BTC` and another deployer's BTC have distinct keys; a fill in one updates exactly one position. |
| Listing / future notice | Listing effective 12:00, received 11:00: reject 11:59 new position; allow eligibility evaluation at 12:00 only with other gates. Notice receipt after decision rejects regardless of effective timestamp. |
| Explicit 2-for-1 split | q=10, entry=80, mark=100 → q=20, entry=40, mark=50: notional remains 1,000; unrealized PnL remains 200; cash unchanged. Only for a notice specifying this transformation. |
| Cash-dividend special funding | q=10, D=0.50, mark=50, rate=−D/mark=−0.01 → +5 cash; q=−10 → −5. No quantity change. A separate −0.50 mark move produces −5 long PnL; together zero in this idealized fixture. |
| Reference roll | Reference mapping 80→82 alone changes no cash/quantity. If a separate derivative mark event moves 80→82 for q=10, ordinary mark PnL is +20; no second “roll profit.” |
| DST / early close | NY 09:30 on March 6, 2026 →14:30 UTC; March 9 →13:30 UTC. November 27 early close 13:00 NY→18:00 UTC; reference closed afterward even if perp remains open. |
| Stale / reopening reference | Reference observation at 10:00 remains age 120 seconds at 10:02, even when forwarded at 10:01. With 60-second freshness requirement reject new risk; a fresh 10:03 update is a new event, not retroactive correction. |
| Separate currencies | After the funding fixtures, B=998 USDT, H=499.70 USDC. With 0.99 USD/USDT and 1.01 USD/USDC, report 1,492.717 USD. Keep each native balance; no cash transfer. Stale conversion blocks affected new risk. |
| Separate collateral pools | Account A has 10 available, account B has 1,000; a proposed A reservation of 11 is rejected despite aggregate 1,010. Rejection changes neither balance nor existing reserves. |
| Pending orders | Cash 100, current requirement 60, pending worst-case reserve 30, fee buffer 5 leaves 5; new requirement 6 is rejected. Cancellation releases 30 only after a reconciled terminal event. |
| Duplicate fill / restart | Same event ID and payload applied twice yields one economic update and identical restart hash. Same ID with changed quantity fails without mutation. Same-time ordinary/special funding have different IDs. |
| Future mutation | Append unavailable future prices, revised specs or later corporate notices: all earlier feature hashes, decisions and ledger prefixes remain byte-identical. |

For a derivative with signed contracts q, multiplier m and compatible settlement
price p, notional is qmp, mark PnL is qmΔp, and ordinary funding cash flow is
−qm×reference×rate. Validate the meaning of q, m, reference and settlement first.
Quanto contracts require a separate payoff contract; generic FX conversion is not
an adequate substitute. None of the unknown catalog multipliers is guessed here.

XA30–XA34 design complete. Next implementation would begin with identity/time/action
fixtures and local adapters, not generalize the current three-asset runner in place.
