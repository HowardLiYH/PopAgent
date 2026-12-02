# PC0–PC4: final frozen research package

Adopted December 2, 2026; baseline main `3fa1665992acf325913a4c16abf85ae48e549b16`
(PR72; CI46817115759 succeeded). The two owner documents are locally preserved in
`.evidence/pc-adoption-001/`. This package supersedes open-ended continuation.
FI has not started in this repository; it is not run or a prerequisite. OI remains
blocked, with no automatic resumption. Canonical completion remains78/126.

## Question and stopping rule

Does frozen shared-and-specialized variance prediction improve constrained risk
decisions over conventional forecasts? This is an exploratory empirical assessment,
not a new MoE, controller, alpha claim, untouched test or variance-proper scoring theorem.
Complete PC0–PC4 regardless of sign. No tuning, new fitting, selection or extra study.

- [x] PC0: literature, claim boundaries, committed protocol and analysis code.
- [x] PC1: archive/forecast identity, causal clocks, common calendar and source rights.
- [ ] PC2: fixed-basket diagnostic, all12 operational cases plus cash, independent
  reconciliation and source-driven restore/reproduction.
- [ ] PC3: self-contained LaTeX manuscript, supplement, reproducible figures, checked PDF.
- [ ] PC4: interview materials, claim audit, README/checkpoint, merged deliverables; stop.

## Frozen design

2025-01-01 through2025-12-31 inclusive,365 UTC origins, BTCUSDT/ETHUSDT/SOLUSDT.
Use the archived1095 model rows, their three fixed seeds3701/3702/3703 (arithmetic
mean variance), and pinned108 MR checkpoints; no new fit. B0=EWMA, B1=local HAR,
B2=V3 pooled HAR, B4=direct context, B5=uniform heads, MR-S=soft routing. B3/V4 is
descriptive forecast-only. B4 has43 correction parameters, MR-S42; B5 is smaller.
All original configuration and source files are hash locked in `pc0-freeze-001`.

Feature_end=origin−1h; feature_end+5min<origin. Fit cutoff<=origin, all training
label maturities<cutoff. Restore forecasts from checkpoint/scaler states and compare
to retained values before downstream scoring. No target column enters inference.
XV next-day target is the sum of24 squared hourly native trade log returns using25
valid endpoints. Common Q is the sum of synchronous outer products. EF's cached
`valid` trade flag preserves native positive-volume/trade-count eligibility; the
adapter uses it solely as a validity indicator, never as a liquidity measurement.
XP correlation averages the last60 valid daily Q matrices strictly satisfying
day+24h+5min<origin, requires30, and shrinks correlation80% toward itself/20% I.
Common R for every arm; Sigma=diag(sqrt(v)) R diag(sqrt(v)). No calendar compression.
Report raw,eligible,paired dates/rows, missing and suppressed origins before scores.

Fixed basket b=(1/3,1/3,1/3), daily tau=.10/sqrt(365), gross limit1, asset cap.25,
therefore s_max=.75. h=b'Sigma b, y=b'Qb. s(z)=min(.75,tau/sqrt(z)); s(0)=.75.
J(s;z)=(s sqrt(z)/tau−1)^2. R=J(s(h);y)−J(s(y);y), evaluator-only oracle.
Primary: date-mean R(MR-S)−R(B4). Circular calendar bootstrap14days,2000 draws,
seed20261202;7/28day sensitivities; >=20 observed dates, >=4 calendar and observed
blocks. No post-outcome threshold or equivalence claim. All other contrasts are
descriptive. Report J,R, h,y,scale/risk gaps/over-target, joint/one/neither cap fractions,
scale-difference distribution, basket normalized QLIKE on y>0, absolute log(h)+y/h
on all eligible y>=0 and original marginal losses. Both uncapped: R=(sqrt(y/h)−1)^2;
QLIKE=y/h−log(y/h)−1. They differ; caps can produce identical actions.

Operational: original XP inverse-volatility long-P1 allocator (a_i=1/sqrt(v_i),
u=a/sum(a), scale=min(1,tau/sqrt(u'Sigma u)), clip individual weights to.25,
recheck risk target). This changes direction, so it is separate from the diagnostic.
Original ER scenario B,10000USDT,5bp fee+1bp slippage and10+2stress, all6arms,
plus cash control. All365 decisions retained. If any arm lacks a valid forecast or
common causal R, suppress that date for **all** arms, hold the entire existing book,
and continue valuations/funding/order expiry. Missing Q suppresses diagnostic scoring,
not operational decisions. No artificial reset, funding omission or silent price skip.
Native later hourly open fills, native mark valuation and ordinary funding reference
remain distinct; exact decimal independent account reconciliation and restored journals.
Report actual quantities, weights/tracking at fill completion, residual positions,
uncapped/capped forecast variance, turnover/costs/funding/gross/net/cash/equity risk.
Daily equity-return volatility uses the existing ER daily sampling implementation.
Execution has incomplete historical rules, assumed full depth, no intrahour liquidation.

## Resources, publication and verification

$0, zero market-data/account requests, CPU, one BLAS thread,6GB disk reserve,
150MB total new retained evidence including failures, copies, extraction, figures
and reproduction;45min per compute phase. Ordinary primary literature reads only.
No orders, schedules, loggers, collector access/changes or reserved2027/MPP outcomes.
No previous protocol guard is relaxed. Keep raw/restricted data and weights local.
Public derived files<=1MB each,<=5MB/run; complete permitted journals archived locally
with hashes/source-driven reproduction. Local restore is not an independent backup.
Protect1941 pre-package files; only six designated current-status documents may change.

Commit analysis code before first downstream outcome. Test causal mutation, positive
eligibility, PSD/common dates/caps, analytic and independent numerical solutions,
zero variance, no operations and different diagnostic/operational directions. Preserve
all failures, no selective trials. Reproduce all accepted forecasts/scores/journal hashes
from a fresh extracted source bundle without training. Check each state against the
independent cashbook. Publish and merge checked stages under standing authority.
Author identities/contributions/AI disclosure require owner review; no submission,
preprint upload or repository rename. Stop at the final manuscript checkpoint.
