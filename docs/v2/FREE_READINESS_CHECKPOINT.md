# Free follow-up readiness checkpoint — SF3

**SF1–SF3 complete within the free, offline scope.** Options and TradFi clarification are merged in PR47/48. The cached readiness audit, complete manuscript draft and final dependency map finish this stage. No model is promoted; source rights, missing history and independent confirmation remain actual blockers. The master is now **74/126 validated,52 unchecked**: only P94 manuscript preparation is newly completed. D05 remains partial; diagnostic estimates are not exact independent sample counts.

## What the cached audit establishes

The hash-locked XV panel has229,739 hourly bars and9,577 daily candidates;9,076 pass feature/target/maturity masks. All13 assets share178 usable candidate dates. This does not expand the123-date XP risk/financial sample: forecast training and funding/covariance restrictions still apply. Raw rows, mature labels, matched dates and fitted forecast rows are different denominators.

| Asset | Hourly rows | Daily candidates | Usable mature feature/target rows | Excluded |
|---|---:|---:|---:|---:|
| AAPLUSDT | 5003 | 209 | 178 | 31 |
| BTCUSDT | 59904 | 2496 | 2434 | 62 |
| BZUSDT | 5127 | 214 | 183 | 31 |
| CLUSDT | 5127 | 214 | 183 | 31 |
| ETHUSDT | 59904 | 2496 | 2434 | 62 |
| NVDAUSDT | 5266 | 220 | 189 | 31 |
| QQQUSDT | 5003 | 209 | 178 | 31 |
| SOLUSDT | 53328 | 2222 | 2160 | 62 |
| SPYUSDT | 5003 | 209 | 178 | 31 |
| TSLAUSDT | 6634 | 277 | 246 | 31 |
| TSMUSDT | 5002 | 209 | 178 | 31 |
| XAGUSDT | 7142 | 298 | 267 | 31 |
| XAUUSDT | 7296 | 304 | 268 | 36 |

[Machine matrix](../../artifacts/v2/free-readiness-001/readiness.json) retains all seven existing dataset groups, hashes, per-asset clocks/source versions, units, exclusions, matched windows, rights and costs. It adds SF1 quality flags and SF2 unchanged gaps/rule conflicts. Unsupported clocks remain unknown. Earlier pilot lineage has not been reconstructed by this audit, so D05 is not checked as fully validated.

## Dependence diagnostics and numerical correction

The frozen scope includes every non-price variant against price in both local/pooled O1 and flow models: ten contrasts. For each, first average paired BTC/ETH Q-loss differences by date, then calculate a13-lag Bartlett HAC variance ratio. No fit, score search, new p-value, power claim or financial replay is performed. [Method reference](https://www.statsmodels.org/stable/generated/statsmodels.stats.sandwich_covariance.cov_hac.html); the exact definition/assumptions are in the committed configs and manuscript.

| Study | Scope | Variant vs price | Actual dates | Estimated effective dates |
|---|---|---|---:|---:|
| options | local | information | 98 | 106.40 |
| options | local | own_lag | 98 | 286.84 |
| options | pooled | information | 98 | 124.58 |
| options | pooled | own_lag | 98 | 92.42 |
| flow | local | information | 365 | 344.21 |
| flow | local | own_lag | 365 | 669.89 |
| flow | local | static | 365 | undefined: numerical zero |
| flow | pooled | information | 365 | 328.55 |
| flow | pooled | own_lag | 365 | 677.12 |
| flow | pooled | static | 365 | undefined: numerical zero |

These contrast-specific estimates can exceed actual dates because negative serial covariance reduces the estimated variance of the mean. They do not create independent observations or new market regimes. Stationarity and truncation assumptions are unverified, so the earlier14-day-block intervals and stopping decisions remain authoritative. O1 still has98 dates/seven full blocks; flow has365 dates/26 full blocks. Block counts themselves are not proof of independent blocks.

The first audit is retained at `.evidence/free-readiness-001`. Its static-zero control differed only at floating roundoff yet produced a numeric ratio. The separately committed v2 numerical clarification marks demeaned contrasts within1e-12 as degenerate, preserving both results/configs; the accepted output is `.evidence/free-readiness-001-r2`. Eight nondegenerate diagnostic values are unchanged. This correction adds no model choice or efficacy inference.

## Completed manuscript preparation

[Research manuscript draft](RESEARCH_MANUSCRIPT_DRAFT.md) now covers task, prior art, hierarchy equivalence and score algebra, assumptions, source provenance, synthetic and market results, negative findings, ablations, accounting limitations, implementation boundaries and reproducibility. Primary literature was checked online; the first Corsi publisher fetch failed, while its indexed publisher abstract and author university record were available. No inaccessible source text is claimed to have been read.

P94 asks to **prepare** the paper. This deliverable is now prepared and its claims mapped to preserved results; journal submission, authorship decisions and independent external reproduction are not claimed. Those remaining decisions do not turn a completed draft back into an absent preparation deliverable. G8/G9, financial confirmation and live eligibility are unchanged.

## Reproduction and remaining dependencies

Restore the complete local SF3 bundle using its [manifest](../../artifacts/v2/free-readiness-001/archive.json), then run `PYTHONPATH=. python tools/v2/audit_free_readiness.py --output .evidence/owner-readiness-audit` in a Git checkout with a fresh output path. Input hashes and committed config are checked. The suite runs with network and subprocess access denied inside the test guard. Raw input bundles remain local, not a remote backup.

[Exact remaining task conditions](FREE_REMAINING_TASKS.md) retain52 unchecked master tasks. Missing historical evidence/rights requires source clarification; prospective measurements require a separately authorized observation/activation plan; reserved samples need an informative freeze and explicit opening approval; higher capacity needs a justified workload. Optional advanced learners are not enabled to fill checklist boxes. No further market request, account, provider message, paid source, collector change or reserved-outcome read is taken.

The free market batch closes at8requests/5,641bytes/$0; documentation reads are separate (web reader bytes unknown). All schedules remain cancelled, logger disabled, and live/test order transport unused. Local automation inventory contained0 records at the final audit. [Verification/budget](../../artifacts/v2/free-readiness-001/verification.json) and [restore](../../artifacts/v2/free-readiness-001/restore.json) record actual measurements.

Final verification:271 V2 tests, Ruff lint/159-file format pass,90 checked local links, all1,641 protected hashes unchanged. Complete new evidence snapshot51,022,928bytes plus a500,000-byte final-receipt allowance fits100MB; free disk8,882,343,936bytes exceeds6GB. The217-file SF3 archive restores and regenerates all non-runtime readiness fields exactly. [Storage inventory](../../artifacts/v2/free-readiness-001/storage_inventory.json) · [Exact reproduction](../../artifacts/v2/free-readiness-001/reproduction.json).

SF2 merged [PR48](https://github.com/HowardLiYH/PopAgent/pull/48) at3bdcd52 after CI46728402178/46728354933 passed. SF1 merged [PR47](https://github.com/HowardLiYH/PopAgent/pull/47) at a4c6b42. Final SF3 CI/merge is recorded in GitHub history.
