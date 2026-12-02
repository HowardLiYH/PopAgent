# ER0–ER6 final checkpoint — December 1, 2026

**The adopted ER package is complete; the master roadmap remains 78/126 validated,
with 48 explicit remaining dependencies.** This delivery strengthens frozen-model
execution sensitivity and reproducibility. It does not certify historical exchange
execution, establish alpha or authorize operations. Models, earlier results and
the January–March 2027 / MPP 9400–9411 reservations are unchanged.

## Delivered and checked

- [x] ER0: froze all cases, scenarios, source hashes and resource limits before outcomes.
- [x] ER1: added tested order rounding/admission with independent risk and cashbooks.
- [x] ER2: ran every one of the 13 frozen cases under both B and C; retained A unchanged.
- [x] ER3: retained complete journals, verified fresh restores and reproduced all 26
  journals byte-for-byte from source; recorded the independent-backup dependency.
- [x] ER4: reviewed six source routes using public documentation and prepared five
  unsent clarification drafts. No sample, HEAD, account or provider action occurred.
- [x] ER5: documented the conditional scientific decision without fitting or search.
- [x] ER6: reconciled all 48 remaining canonical IDs, current gates and stopping rules.

The [implementation plan](ER_EXECUTION_PLAN.md), [all-case results](ER_RULE_AWARE_RESULTS.md),
[source decisions](ER_DATA_ACCESS_DECISIONS.md), [scientific decision](ER_SCIENTIFIC_DECISION.md)
and [48-task dependency register](ER_REMAINING_TASKS.md) provide the detailed evidence.
The canonical definitions and checkboxes in [PROGRESS](PROGRESS.md) remain unchanged.

## What the result means

All directional P2 cases remain positive under the named execution assumptions;
all long-only P1 cases remain negative; cash stays zero. The full 13-case table is
reported, including duplicate R1/R2 controls and both cost levels. For orientation:

| Directional case | Original A | Dated-rule B | Current-rule C counterfactual |
|---|---:|---:|---:|
| R0, base cost | +3.9762% | +3.8158% | +4.0562% |
| R0, double cost | +2.9327% | +2.8220% | +3.1205% |
| R1/R2, base cost | +4.2116% | +4.5638% | +4.5787% |
| R1/R2, double cost | +2.7087% | +3.2181% | +3.1211% |

R0 also remains positive, R1/R2 are identical on this mature crypto cohort, and
BTC/ETH gains offset SOL losses. These findings do not isolate an incremental HAR
or population-model advantage. B mixes dated notices with explicitly named unknown
rule assumptions; C applies current metadata counterfactually. Fees/slippage and
hourly full-quantity fills are modeled. Historical depth, impact, account fees,
complete effective rules, maintenance and liquidation remain unresolved. No model
or rule scenario was selected from the observed returns.

## Verification and complete evidence

The suite passes **320 offline tests** locally and in the ER3 GitHub CI matrix on
Python 3.11/3.12, with lint, formatting and artifact-budget checks. The new adapter,
lossless section store and corrected canonical reproducer have dedicated tests.
All **1,790 protected files** retain their frozen hashes. Six current-status
documents are the explicitly permitted exceptions; original models/results are
not exceptions. The closing [audit receipt](../../artifacts/v2/er6-close-001/audit.json)
checks preserved files, task counts, document links, resource limits and archives.

All **26 complete journals** reproduce from the fresh restored source inputs,
including canonical and original compressed checksums, derived statistics,
independent cashbooks and restart checks. Maximum cashbook discrepancy is
**9.5e-35**, below the frozen **1e-18** tolerance. This is same-agent source
reproducibility, not independent human replication or new market confirmation.

| Compute phase | Elapsed seconds | Peak process RSS |
|---|---:|---:|
| All 13 B cases | 167.112 | 485.1 MB |
| All 13 C cases and archive construction | 311.791 | 502.5 MB |
| Full restored-source reproduction, 26 cases | 351.185 | 528.3 MB |

Each phase is below its 45-minute limit. The complete main archive is
**47,743,800 bytes**, SHA-256
`2e8cbb4387adb1c5ee6a669e62af7871ed1d9430fa6fe72fe2815a5b4af31b07`.
Its 327 members restore to **49,030,893 bytes**, retaining 26 cases in 215 unique
compressed sections. A **4,050-byte companion** supplies the corrected canonical
reproducer without replacing the original archive. The original B bundles remain.
No case, negative result or failed-attempt evidence was deleted.

After the owner freed space, execution resumed with the unchanged **6 GB reserve**
and **150 MB total retained ER evidence cap**. Approximately **128.6 MB** is retained,
including archives, restores, source, reports, failed-attempt receipts, staging and
caches; the closing receipt records the measured total. The additional 8 MB closing
allowance still fits below the cap. Free space was approximately **13.5 GB** at
closure. These measurements are a checkpoint, not a guarantee about later disk use.
Direct data/API spend is **$0**, with **zero new market-data requests and model fits**.

The [backup manifest](../../artifacts/v2/er3-backup-001/dependencies.json) also verifies
15 pre-existing dependency archives totaling 492,432,111 bytes. Large complete
bundles remain local and are not contained in a GitHub clone. Source lineage and
restore instructions are in [ER backup and reproduction](ER_BACKUP_AND_REPRODUCTION.md).
There is still no verified independent backup; S02 remains partial.

## Three concrete owner decisions

1. **Free execution-data feasibility:** consider the exact one-object BTC best-quote
   sample proposal in [ER4](ER_DATA_ACCESS_DECISIONS.md#proposed-next-sample--not-authorized-or-downloaded).
   It has explicit byte, time, disk and request caps. Coverage and file size remain
   unverified; a best-quote sample alone cannot validate annual capacity or impact.
2. **Options history:** check whether the institution already licenses WRDS
   OptionMetrics and permits this project's exports/research. The unsent inquiry
   identifies instruments, units, delivery clocks, corrections and sharing rights.
   No purchase or account access is implied.
3. **Evidence durability:** choose an independent destination for the exact archive
   set and authorize a hash-verified copy and restore. An existing external drive or
   approved institutional location may suffice; none has been assumed or accessed.

Provider clarification drafts remain unsent. Exact TradFi settlement and Reservoir
availability/version questions remain open. No further acquisition, fitting,
primary-sample access or deployment follows automatically from these proposals.

```mermaid
flowchart TD
 E[ER complete: frozen cases and exact reproduction] --> Q[Possible bounded quote feasibility check]
 E --> O[Institutional options entitlement check]
 E --> B[Independent archive destination]
 Q --> F[Freeze a data-supported execution study]
 O --> H[Freeze a specific information-value hypothesis]
 B --> R[Verify copy and restore]
 F --> A[Separate authorization before execution]
 H --> A
 R --> S[Durability acceptance within approved scope]
 L[Schedules and live/test trading disabled] -.-> E
```

## Publication and stopping point

Stages ER0, ER1, ER2a, ER2–ER3 and ER4 are published through PRs
[#60](https://github.com/HowardLiYH/PopAgent/pull/60),
[#61](https://github.com/HowardLiYH/PopAgent/pull/61),
[#62](https://github.com/HowardLiYH/PopAgent/pull/62),
[#63](https://github.com/HowardLiYH/PopAgent/pull/63) and
[#64](https://github.com/HowardLiYH/PopAgent/pull/64).
This final ER5–ER6 stage is merged only after its own CI succeeds under the owner's
standing instruction. No personal PR-review gate is reintroduced.

Stop after this bounded package. Keep schedules cancelled, optional loggers and
live/test trading disabled, and reservations locked. ER performed no fresh collector
read or configuration change; the December 1 RA snapshot remains dated evidence.
The master roadmap's 48 scientific, data, durability and operational dependencies
remain visible rather than being marked complete from this scoped engineering result.
