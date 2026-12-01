# XP7: confirmation remains deferred

The completed development-only calculation is for **simple pooling V3 versus local
HAR V1**, not V4. No reserved outcome, new listing history or future forecast was
opened. [All scenarios and cohort diagnostics](../../artifacts/v2/xpr-planning-001-r2/planning.json)
remain descriptive planning evidence, not a powered confirmation protocol.

The source has 383 common young-contract rows, but only 123 observed dates,
10 instruments, six distinct UTC listing dates and four asset classes on one venue.
Rows sharing market dates do not provide 383 independent observations. Listing
cohorts and calendar blocks measure different dependence; neither substitutes for
the other. The original run counted exact launch timestamps as ten cohorts; retained
run `xpr-planning-001-r2` corrects this to six calendar dates without changing the
overall effect or block-SD calculation.

The date-equal observed improvement is 0.193168 normalized QLIKE units. Baseline
Q is 0.872417; a 3% meaningful-effect boundary is 0.026173 units. The development
standard deviations of non-overlapping calendar-block means are 0.435860, 0.392367
and 0.369230 for 7/14/28-day blocks, with only 18/9/4 usable blocks respectively.
The published SD resampling ranges are descriptive with so few dependent blocks.
Leave-one-class and leave-one-listing-day diagnostics and pairwise class correlations
are retained in the JSON. They cannot establish a stable prospective variance.

## Planning arithmetic and its assumptions

Let delta be the assumed future mean improvement, b the minimum improvement the
decision must exceed, s the standard deviation of an independent block mean, and
n the number of independent blocks. Under a normal approximation, the uncertainty
of their average is s/sqrt(n). To separate delta from b with two-sided alpha 0.05
and illustrative 80% power, the simple planning condition is:

```text
(delta - b) / (s / sqrt(n)) >= z(0.975) + z(0.80)
n >= [(1.959964 + 0.841621) * s / (delta - b)]^2
required blocks = ceil(n), provided delta > b.
```

If delta equals the decision boundary, this formula gives no finite sample size.
The small meaningful boundary is therefore not automatically a suitable planning
alternative. Multiplying block counts by 14 gives a conditional calendar translation,
not a promised collection duration or evidence that blocks really are independent.

| 14-day scenario | SD multiplier | Against zero: blocks / days | Against 3% boundary: blocks / days |
|---|---:|---:|---:|
| Small effect 0.026173 | 1 | 1,765 / 24,710 | No finite size |
| Half observed effect 0.096584 | 1 | 130 / 1,820 | 244 / 3,416 |
| Observed effect 0.193168 | 1 | 33 / 462 | 44 / 616 |
| Observed effect, inflated uncertainty | 1.5 | 73 / 1,022 | 98 / 1,372 |
| Observed effect, inflated uncertainty | 2 | 130 / 1,820 | 174 / 2,436 |

All 54 combinations of effect, SD multiplier, 7/14/28-day block length and boundary
are reported, including unfavorable and infeasible cases. The 730-day flag in the
JSON is only an arithmetic illustration; it is not an approved horizon. The apparent
33-block case assumes the pilot effect transfers without shrinkage and its variance
is known well enough. Selection, listing shocks and few blocks make that optimistic.
It does not establish 80% power for the full decision, which would also need coverage,
protected-subgroup behavior and operational/source acceptance.

## Decision and feasible prerequisites

**DEFER confirmation.** No justified listing arrival rate, eligible cohort count or
future coverage probability has been established. A future proposal would need a
predeclared new-listing frame, independently verified launch dates, enough lawful
history for the fixed young-contract window, and a rule for source failure and
delisting. Genuinely uninspected histories could be considered separately if lawful;
none was acquired here. Same-underlying instruments across venues must be clustered,
not counted as new independent listings. No HIP-3 acquisition is authorized.

The reviewer-reported utility difference is not a sample-size input; its exact script,
data hashes and conventions were unavailable. The optional theoretical utility score
is omitted rather than conflated with capped, cost-bearing portfolio wealth.
The disabled January–March 2027 reserve and unused MPP seeds stay untouched.

Reproduction: `tools/v2/plan_xpr_confirmation.py`, committed in `96690a7`, with exact
source/script hashes in the receipt. It deliberately refuses to overwrite its run
directory. The complete planning bundle includes the development loss input; see
[restore instructions](XPR_REPRODUCE.md). No future horizon or schedule is selected.
