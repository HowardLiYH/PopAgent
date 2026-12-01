# Liquidation feasibility: source-specific stop at B−1

**No paid acquisition or predictive backtest is justified yet.** The free subset
supports map/schema engineering; it does not support the proposed daily,
snapshot-relative tradable study. This stops the affected task, not all liquidation
risk research. See the [acquisition plan](RESERVOIR_ACQUISITION_PLAN.md) for evidence,
source URLs, conditional budget and unsent provider questions.

## Evidence and scope

Source revision `6b40203b4363771c26d4b1ecfda7dca92263e3d4` is unchanged from the
published free pilot. Seven design snapshot dates are available through June 2026:
December 15, 2025 and the first of January–June 2026; none are consecutive. This
package verified their exact cached hashes/Parquet schemas and December 2025 fill
schema only. It did not rerun the 202 MB downloader, load additional test labels,
fit models or infer marks from trade candles.

The existing 13-date audit found missing liquidation thresholds, with lower coverage
for SOL; its internal balance and map-conservation checks passed. Those remain
engineering checks. Cross-margin estimates depend on collateral and other positions;
a threshold crossing does not imply a forced liquidation, and a null threshold is
missing information, not zero risk. Neither balanced long/short sums nor inferred
notional/size prices independently validates historical venue OI or marks.

## The temporal failure

Three timestamps serve different purposes:

- **Event time:** the block/state represented by a position snapshot.
- **Source availability:** when this exact version became usable through the declared source.
- **Receipt:** when our system actually obtained it and finished processing.

A permitted prediction cutoff must be no earlier than availability/receipt and
processing completion for **every** feature. The provider's general next-day schedule
cannot certify a particular historical object. Its later snapshot regeneration
requires version lineage; an old state reconstructed today does not imply our
source could supply that version at the old state time.

For illustration only: a state at day D 00:05, published at D+1 12:00, is nearly
36 hours old at publication. Its D+1 00:05 snapshot-relative 24-hour endpoint has
already passed. Evaluating that endpoint as a live forecast would use inaccessible
information. A new 24-hour target starting at actual receipt asks a different,
staler-information question and requires a separately frozen design. The example
is arithmetic, not an assertion of a specific object's release time.

```mermaid
flowchart LR
    State["Economic state at block t"] --> Rebuild["File version / possible later reconstruction"]
    Rebuild --> Publish["Source availability evidence"]
    Publish --> Receive["Actual receipt + processing"]
    Receive --> Predict["Earliest defensible prediction"]
    Predict --> Label["Future compatible mark/event label"]
```

File names or matching notional/size to a price path might identify economic time,
but cannot establish publication. Monthly renamed copies presently lack the exact
block/time. A retrospective economic-map calibration could still be useful under an
explicit nontradable estimand once compatible marks/events exist; it is not executed
here. Neither the few monthly dates nor numerous correlated wallets/price bands
supply a defensible daily effective sample size or planning power.

## Dataset-specific gates

| Requirement | Decision | Consequence |
|---|---|---|
| Existing free files/version/hash and parser fields | PASS for inspected subset | Reuse cached engineering evidence |
| Consecutive daily design panel | FAIL for free subset; S3 unknown | Seven sparse design dates, zero consecutive pairs; no daily predictive study |
| Required effective sample size/rare-event power | INCONCLUSIVE | No valid loss/dependence panel; no invented power estimate |
| Snapshot economic capture time | FAIL in free file metadata; S3 advertised | Need verifiable block/time correspondence |
| Original availability and version provenance | BLOCKED | Next-day schedule and October regeneration do not certify past access |
| Forced-close schema | PASS for existing inspected examples | Fragment grouping, backstop/ADL treatment and completeness still need full declared validation |
| Compatible mark/OI history and resolution | BLOCKED | Trade OHLCV and liquidation-event marks do not supply the required continuous mark path |
| Source-specific licensing and resource planning | PASS for public documentation plan | CC BY 4.0 attribution; wallet rows kept local; actual object permissions/classes unverified |
| Paid access/budget/profile | NOT AUTHORIZED | No requester-pays request, including LIST/HEAD |
| B3/B4 economic calibration | DEFERRED | No map-hit/forced-close or staleness efficacy calculation |
| B6 predictive protocol / held-out opening | DEFERRED | Feasibility gates do not justify a frozen efficacy protocol yet |

The proposed 300-consecutive-pair screen is a planning screen, not a universal law.
The free design dates fail it. Increasing asset/band counts does not manufacture
independent dates. There is no basis to estimate a reliable MDE or choose among
T1 hit probability, T2 conditional amplification and T3 risk on this sparse evidence.
Do not soften the screen after examining outcomes; a different bounded design would
need justification and approval before new primary labels.

## What could change the decision

First seek documentary original-version/availability evidence and a compatible
mark/OI source. The plan contains a concrete optional <=1 GB / $1 metadata/sample
request **only if** that resolves a useful question; no immediate purchase is
recommended. A provider-supplied small free metadata example could avoid spending.
No messages have been sent on the user's behalf.

A prospective source with actual receipts may make receipt-time risk prediction
possible; D's capture sketch is a proposal, not an installed service. A snapshot-time
retrospective study would need to acknowledge its hypothetical information set.
The inspected July–November evidence cannot be silently renamed untouched, and
January–March 2027 remains disabled/reserved under the separate V2 agreement.

L1–L4 are not permanently invalidated; L5–L8, options, unrelated datasets and
portfolio expansions remain deferred. B−1 is complete with an explicit source/timing
stop. No B0–B6 implementation task is checked complete by this decision.
