# ER: frozen rule-aware execution and documentary data access

The owner adopted the post-RA ER0–ER6 package and subsequently instructed resumption
after freeing disk space. Baseline main is `ac064735c61d2a7e107a337e1bfc08b0361f3418`:
78/126 canonical acceptances, 48 remaining, 297 passing offline tests. This is an
additive execution sensitivity study on already inspected 2025 development data.
It cannot establish new alpha or complete historical venue certification.

## Package checklist

- [x] ER0: reconcile current status, verify cached inputs and archive hashes, freeze
  the full comparison and resource envelope before outcomes.
- [x] ER1: implement and validate additive rule-aware admission and rounding.
- [x] ER2: execute all 13 original cases under both frozen B and C scenarios.
- [x] ER3: preserve complete journals, restore/reproduce results and pin backup dependencies.
- [x] ER4: resolve documentary access choices and prepare unsent clarification requests.
- [x] ER5: record the conditional scientific decision, without new model fitting.
- [x] ER6: reconcile all 48 remaining canonical tasks and close this bounded package.

## Frozen comparison

[Machine-readable protocol](../../configs/v2/er_frozen.json) and
[envelope](../../configs/v2/er_envelope.json) must be committed before execution.
[Preflight](../../artifacts/v2/er0-freeze-001/preflight.json) verifies 17 normalized
input files, every original EF-config input, and the EF3/RA1/RA2/RA4 archive hashes.
[Protected inventory](../../artifacts/v2/er0-freeze-001/protected.json) pins 1,790
existing tracked files; only six named current-status documents are exceptions.
Do not modify original engines, models, decision tapes, settings or results.

| Scenario | Scope and limitation |
|---|---|
| A | Existing EF result and journals, hash-pinned reference; never rewritten. |
| B | Dated BTC 100 / ETH 20 USDT minimum-notional scenarios; SOL minimum quantity 1, then 0.01 at the scheduled April 9, 2025 09:30 UTC transition. Actual activation is not verified. Unknown step, maxima and other minima inherit explicitly named EF research assumptions: step 0.000001, BTC/ETH minQty 0.000001, SOL minimum notional 1, no maximum. These assumptions are not historical facts. |
| C | RA1 current metadata applied counterfactually to 2025: BTC/ETH minQty and step 0.001, SOL 0.01; minimum notional 50/20/5; market maxima 120/2000/80000. It is not 2025 metadata. |
| D | Omitted before outcomes: the original intent contains no explicit reduceOnly flag. No inferred notional exemption for a reduction or reversal. |

All 13 cases are retained: P0 cash and P1/P2 × R0/R1/R2 × base/double costs.
Duplicate R1/R2 results on mature crypto remain visible. No post-result winner
selection, model refit, target change, capital adjustment or cost tuning is allowed.
Fees remain 5/10 bps and adverse slippage 1/2 bps, as research assumptions.

At each existing daily decision, compute desired quantity from that scenario's
equity, original weights and strictly eligible mark. Round the signed order delta
toward zero on the applicable quantity grid; reject subminimum/overmaximum orders
without rounding up, accumulating residuals or adding extra decision times. Record
desired, rounded, admitted, filled and residual exposures, with every reason.
Independent risk evaluates rounded targets and pending exposure. Original later
native trade-open fills, fill drift checks, funding events, pre-effective inventory,
mark valuation and independent cashbook remain in force. The hourly admission mark
is a modeled proxy; no future bar or fictitious instantaneous mark is substituted.
Do not apply a limit-price tick test to an average simulated market fill price.

Unsupported rule versions are `UNKNOWN` and unassessable. Missing eligible prices
cannot become zero or silent trade-price fallbacks. Historical notional, lot and
price-rule uncertainty must remain visible in every result. Full journals and
restart checks must reconcile to the independent cashbook within 1e-18.

## Resources, publication and operations

The new ER envelope restores the 6 GB free-disk reserve. The earlier RA 3 GB
exception does not apply. The owner freed space; the new preflight records more
than the required 6.15 GB available. Total ER evidence is capped at 150 MB including
failed attempts, scratch retained, archives, extraction and reproduction copies.
Each compute phase is capped at 45 minutes. Reserve four copies of compressed case
evidence plus an 8 MB closing allowance before writes. Measure actual peak RSS and
storage; stop the affected work if the envelope fails, without deleting evidence.

Use cached data only: $0 and zero new market-data requests. ER4 permits ordinary
official documentation reads, recorded separately. No payload download or HEAD,
requester-pays operation, account/login/credential access, WRDS query, provider
contact, purchase, collector read/change, new service or scheduled task. Read only
the dated RA collector snapshot if needed. All paper/live/test order transports
remain disabled, as do schedules and optional loggers.

Push reviewable stages and merge after scoped checks under the owner's standing
authorization. Large evidence stays local with public hashes/manifests. A local
restore is not an independent backup; no external copy is authorized. Protect the
Jan–Mar 2027 and MPP 9400–9411 reservations. Stop after ER6; documentary decisions
and proposed studies do not authorize their execution.

```mermaid
flowchart LR
 W[Frozen weights: all 13 cases] --> Q[Scenario equity and eligible marks]
 R[B: dated scenarios and named assumptions] --> O[Round delta and validate quantity]
 C[C: current metadata counterfactual] --> O
 Q --> O
 O --> I[Independent risk and pending reserves]
 I --> T[Later native trade fills]
 T --> L[Fees, funding and mark ledger]
 L --> J[Independent cashbook and complete journal]
 J --> V[Fresh restore and source reproduction]
 A[Original EF reference unchanged] --> X[All-case comparison; no promotion]
 V --> X
```

## ER1 engineering acceptance

The additive `trading_agents/v2/rule_execution/` package inherits the frozen EF
ledger, independent admission and fill semantics, while recording a complete,
recomputable rule-adapter decision in every proposal. Order delta quantization
uses minQty + n × step and never increases magnitude. Rule rejections preserve
current holdings; risk still evaluates the complete resulting targets. Partial
execution fragments are not incorrectly treated as new minimum-size orders.
The inherited 1e-8 fill-price arithmetic is a numerical research convention, not
an exchange limit-order tick filter. Explicit reduceOnly is unsupported rather
than inferred from a physically reducing quantity.

Twenty-one additional tests cover hand-calculated BTC/ETH/SOL and offset-grid
boundaries, the scheduled SOL transition, dated notional thresholds, unknown and
future versions, missing marks, signed reversal, maximum size, independent risk,
pending orders, early fills, partial execution, expiry, duplicate commands,
tampering, exact checkpoint restore, funding/cashbook arithmetic and storage
reserve boundaries. The full local suite passes 318 tests; the final version
check also passes the targeted ER suite. Original EF/RA/XP files are unchanged.
No new historical replay result was observed before this stage's code/protocol
freeze. The runner stores full case journals and derived tables in deterministic
XZ bundles and reserves archive, extraction and reproduction copies before writing.

## Historical ER2a: dated scenario complete; lossless storage refinement

All 13 B cases completed in 167.1 seconds with 485.1 MB peak process RSS. Full case
journals occupy 30,377,700 bytes. [All B results](../../artifacts/v2/er2-B-001/results.json)
and [receipt](../../artifacts/v2/er2-B-001/receipt.json) retain every control. P2/R0
returns are +3.8158% / +2.8220%; P2/R1 and R2 are +4.5638% / +3.2181% at base/double
cost. P0 is zero and all P1 cases are negative. These are conditional research
scenarios, not verified historical exchange execution; C is still pending.

The initial four literal-copy estimate cannot fit both scenarios within 150 MB.
[Storage layout v2](../../configs/v2/er_storage_v2.json) replaces that storage
implementation only, without changing the original protocol or envelope files,
models, weights, economics or B results. B files remain intact. C is assembled in
RAM directly into a complete B/C archive with content-addressed compressed sections;
identical sections share storage, while all case identities, fields, hashes and
losing outcomes remain. The source-driven replay compares every reconstructed full
canonical and original compressed case byte sequence in RAM, avoiding a fourth
on-disk copy. Fresh restore retains the complete compressed object set.

The actual B packing experiment preserves 13 cases in 112 sections (23,516,740
compressed bytes). Before each C case, reserve an upper bound for the complete
archive and fresh restore plus the unchanged 8 MB closing allowance. Before the
final write, check actual archive and extraction sizes. The 6 GB free reserve,
150 MB total including failed attempts, 45-minute phase limit and no-deletion
rule stay unchanged. A failure to fit is a hard stop, never a partial-data result.
The added corruption/deduplication test brings the offline suite to 319 tests.


Reproducer serialization clarification: the archived first reproducer included a
Python-object equality check between in-memory Decimal quantities and decoded JSON
strings. These are different Python types despite identical canonical evidence.
The additive `tools/v2/reproduce_er_v2.py` compares canonical representations, while
retaining full canonical hashes, original compressed hashes, original source replay
and all cashbook checks. Its small companion archive accompanies the untouched
main bundle. This is a serialization correction, not an economics or result change.


## ER2–ER3 completed result

All 26 B/C cases completed and all 26 full journals reproduced byte-for-byte from
freshly restored source inputs, including every derived table, canonical checksum
and original compressed checksum. The main archive is 47,743,800 bytes and restores
327 members / 49,030,893 bytes, with 215 lossless sections preserving every case.
The corrected reproducer companion is 4,050 bytes; the original archive is intact.
[Full results](ER_RULE_AWARE_RESULTS.md), [archive](../../artifacts/v2/er3-final-001/archive.json),
[reproduction receipt](../../artifacts/v2/er3-final-001/reproduction.json) and
[backup dependency manifest](../../artifacts/v2/er3-backup-001/dependencies.json).
The suite passes 320 offline tests. No model, source, schedule or transport changes.


## ER4 completed documentary review

[Data-access decisions and unsent drafts](ER_DATA_ACCESS_DECISIONS.md) cover all six
requested source routes. The [URL register](../../artifacts/v2/er4-docs-001/source_review.json)
records public documentation and inaccessible pages separately. No market payload,
HEAD, account/WRDS query, provider message or requester-pays operation occurred.
The proposed bounded BTC quote sample remains a future approval item.


## ER5–ER6 completed and stopped

The [scientific decision](ER_SCIENTIFIC_DECISION.md) keeps models fixed and prioritizes
source/execution feasibility before any new model hypothesis. [All 48 remaining
canonical dependencies](ER_REMAINING_TASKS.md) are reconciled against the unchanged
126-task checklist. The [final checkpoint](ER_FINAL_CHECKPOINT.md) records results,
resources, preservation, next owner decisions and the stop. No follow-on action
is authorized merely by completing this bounded package.
