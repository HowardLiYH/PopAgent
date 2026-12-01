# C6 integrated offline research release

**Engineering release available; G8 remains PARTIAL.** Scientific R11, untouched
confirmation, exact TradFi valuation/settlement, calibrated financial tails and full
C1 operational capacity have not passed. No directional model or advanced learning
mechanism is promoted. Default is one BTC EWMA risk forecast and cash. No schedules,
feed activation, actual option positions or orders follow from this release.

## Frozen engineering replay

`full-release-001`, protocol `configs/v2/full_release_frozen.json`, accepted run
`.evidence/full-release-001-r2` from `c54a5ab`:17 cases,5.301 seconds,1,987,664 bytes before
summary,0 market requests,$0. [Receipt](../../artifacts/v2/full-c6-001/integration.json).
The first invocation stopped before creating its output directory because available
disk was below6GB; its log is preserved. The owner subsequently allowed3 GB reserve and
100 MB totalnewC6–C7evidence including archive/restore; free space recovered to10.70GB,
so the accepted run retained the stricter 6 GB guard. No files were deleted by this task.

| Cases | Result and interpretation |
|---|---|
| 1/3/5/13 instruments × cash/fixed reference,8 cases | Cash produces no fills; fixed synthetic directions traverse risk, later fills, partial fill, fee/funding, expiry and mature outcome. All reconcile exactly. |
| 3 instruments ×6 missing domains | Missing price blocks new risk. Removing any optional synthetic domain leaves the complete execution/account state identical; optional outputs are not enabled as directional alpha. |
| Doubled costs; quadrupled risk variance | Fee increases retained; higher variance reduces gross exposure. Both reconcile; this is known-truth sensitivity, not market robustness. |
| Minimal price-only vs full3instrument fixture | Identical engine state and execution assumptions. Full version adds explicitly synthetic feature mappings and evidence only. |

Every case uses unchanged XP allocation, independent risk, simulated OMS and quantity
cashbook. Checkpoints restore by replaying their input journal, not trusting balances.
The new wrapper keeps source/model/horizon/units compatible and feature clocks causal.
All17 cases have zero independent cashbook error. These are synthetic market-event
fixtures, not17historical backtests or venue-accurate P&L. Existing39XP financial
replays and all585,232states remain unchanged. No additional financial efficacy replay.

## Actual research findings and release model cards

| Component | Actual evidence | Release disposition |
|---|---|---|
| EWMA price risk | Existing XV control; scalar .94/.06 dailyRV,30 complete daily inputs,24-hour variance target in squared log returns | Enabled only as research risk control; default cash; no directional forecast. Measured CPUcost retained in versioned registry. |
| Local HAR / simple pooling | Frozen XV/XP exploratory evidence: all-13 joint QLIKE .401833/.401046(age-switched) versusEWMA .456574 over123 common dates | Useful research references, no established incremental joint gain for age switch; archived comparisons unchanged. |
| BTC options index O1 | 98 dates / 196 asset dates,7 complete 14-day blocks; local info-minus-price QLIKE+.02930,CI[-.06311,.18793]; pooled+.01745,CI[-.01790,.06781] | Fixed candidate closed. Actual chain sample has unresolved multiplier/Greek/OI timing; no GEX evidence or options trading. |
| Native taker-flow risk | 365 dates/730 asset dates,26 complete 14-day blocks; local info-minus-price−.00700,CI[-.03294,.01254]; pooled−.00667,CI[-.03063,.01179] | Inconclusive small gain; fixed candidate closed. No post-result source/window tuning or learning expansion. |
| Liquidation, cross-market, learned distributions, hierarchy/memory/routing | No new eligible/promoted source or mechanism | Disabled/deferred; compatible contracts and mathematical fixtures are not real predictive validation. |

Each information study also compares its own-lag and applicable static controls;
[O1 full tables](OPTIONS_INTELLIGENCE_RESULTS.md) and [flow full tables](FLOW_RISK_AND_SOURCE_RESULTS.md)
retain every contrast, interval and attempted variant. Cross-asset rows are dependent:
196 asset dates are 98 dates, not 196 independent observations. Date blocks are a dependence
sensitivity device, not proof of independent block count. No evidence of a clear new
complementary signal justifies scientific R11 or additional learning search this cycle.

[Dataset readiness](../../artifacts/v2/full-c6-001/dataset_readiness.json) records counts,
common windows, units, modeled/observed clocks, lineage, gaps, rights/cost and explicit
unknowns. D05 stays partial: effective IID sample sizes and missing-source clocks are
not invented. [30-cell asset/domain matrix](../../artifacts/v2/full-c6-001/capability_matrix.json)
separates source, implementation, model evidence, integration, enablement and promotion.
Native USDT perps are not cash securities, listed options or HIP-3 execution.

## Methods, prior art and limits

HAR's daily/weekly/monthly volatility components are an established baseline, not a
PopAgent invention ([Corsi,2009](https://academic.oup.com/jfec/article-abstract/7/2/174/856522)).
QLIKE evaluates variance forecasts against a realized proxy; ranking robustness needs
assumptions about that proxy, including conditional unbiasedness, and does not imply
tradable returns ([Patton,2011](https://public.econ.duke.edu/~ap172/Patton_vol_proxies_JoE_2011.pdf)).
For positive target y and forecast f, normalized loss isy/f−log(y/f)−1; rawlog(f) + y/f
differs only by a target-specific constant, so paired rankings on identical targets
agree. Runtime records raw loss; O1/flow comparisons report normalized loss. Independent
scalar arithmetic and finite-difference option gamma checks verify implementation,
not the financial assumptions or source provenance.

Native trade-close RV is not latent integrated variance or a mark-price oracle.
Archive receipt in2026does not establish real-time historical availability. IV risk
information does not identify dealer sign or directional alpha. Unknown settlement
rates/types/references and vendor rights prevent exact TradFi accounting. Conditional
Mathematical/proper-score fixtures do not validate learned market distributions.
No novelty or independent human replication is claimed. A concise manuscript scaffold
is retained locally in the complete C6bundle, **not published as a paper**.

## Release, reproduction and stopping

Registry: `configs/v2/full_release_registry.json`, priceEWMAonly research enablement;
optional failed/unavailable sources disabled, promotedfalse. All acquisition manifests
remain closed:188 requests/75,189,197bytes/$0. This release itself has no external
endpoints or transport. Confirmatory sample/meaningful effect/power remain unapproved;
Jan–Mar2027 andMPP9400–9411 remain untouched. [Prospective proposal](FULL_PROSPECTIVE_PROPOSAL.md)
is disabled and unapproved. [Reviewer commands](FULL_REVIEWER_COMMANDS.md) reproduce
engineering without network and explain local-only data archive access requirements.

G8 cannot pass from CI: R11 is deferred, full target capacity and independent
confirmation remain missing. The [60-task reconciliation](FULL_REMAINING_TASKS.md)
checks7 new scoped engineering/planning tasks, yielding73/126;53remain unchecked.
P85/P86/P87/P94 remain partial; G9 remains blocked on actual prospective evidence.
C7 subsequently completed readiness tests; see the [final bounded checkpoint](FULL_PIPELINE_CHECKPOINT.md). This package is stopped after its authorized delivery.
