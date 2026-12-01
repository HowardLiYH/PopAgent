# Main integration completed — Stage 19

At the user's explicit instruction, PRs **#4–#9 are merged**. Main commit [`6cda2eb`](https://github.com/HowardLiYH/PopAgent/commit/6cda2ebf0c1a4a09cacd0fe34aa310bea2c45891) contains every inspected PR head and has the exact validated Stage 18 source tree. [Merge/preservation evidence](../../artifacts/v2/integration-complete-001/merge.json) rechecks all 115 pilot files and both source locks. Integration CI [46560756414](https://github.com/HowardLiYH/PopAgent/actions/runs/46560756414) passes; V2 now has 123 tests. F07 and scoped M0 are complete; the live pilot worktrees remain unchanged.

Code integration is separate from scientific promotion. The original M4/M5 decisions, existing legacy test failure, running historical experiment, queued memory study and independent-replication requirement remain explicit.

## Historical Stage 17 preparation record


[Draft integration PR #9](https://github.com/HowardLiYH/PopAgent/pull/9) prepares a complete V2 tree against main. It preserves both main and development ancestry; no main merge, live worktree switch, collector change or deployment occurred. The current study continues in [PR #8](https://github.com/HowardLiYH/PopAgent/pull/8).

## What was verified

The [preservation receipt](../../artifacts/v2/integration-review-001/preservation.json) identifies exact branches, trees and source-lock files. All eight main changes since the common ancestor are preserved, allowing only conversion of immutable GitHub links into equivalent local links where files now exist. All **115 tracked pilot files** are byte-identical to `a1ea777`. Every frozen lock entry matches the live and candidate copies: **13 Binance files and seven Hyperliquid files**. Calendar, protocols and models remain frozen.

The PR map is important: #7 merged into M0, then #6 into Hyperliquid; #5 had merged the earlier `a1ea777` revision into the free-pilot branch. The open #4 head therefore lacks V2. PR #9 offers a consolidated review boundary; it does not silently close #4 or claim that the missing propagation is complete.

## Validation and known failure

Fresh network-denied pilot tests: free 9, robustness 6, forward 13, Hyperliquid 16 — **44 passed**. Migration: **21 passed**. Legacy: **40 passed, one existing failure**, `test_should_transfer_respects_frequency`, the same iteration-field mismatch recorded in the M0 audit. No network attempts were recorded. [Per-suite receipts and logs](../../artifacts/v2/integration-review-001).

V2 now passes **103 offline tests**, including two tests of a separate financial reconstruction. [The first nine primary-study exports](../../artifacts/v2/long-auditor-validation-001/development_audit.json) each reconcile all 8,760 hourly states with a self-financing cash calculation using signed fills, fees, actual funding references and marks. Maximum discrepancy is below 1e−12 USDT. This arithmetic does not call the production ledger. The auditor also checks fill timing/expiry, bound approvals, quantities, prediction mass, PSD covariance, proposal limits, mature/pending counts, return/drawdown/turnover and paired comparison reproducibility.

The primary 54-trial study is still running at this delivery. Its code, settings, protocols and original source snapshot are unchanged. Auditing code is separate and cannot tune the experiment. Full publication requires all 54 exports to pass. These are same-agent checks and a separate mathematical reference, **not independent human replication**.

## Remaining acceptance

F07 stays open: review/approval and final main integration are incomplete. Failing legacy behavior stays explicitly outside the validated V2 runtime. L46/P75 wait for the complete study and report; P76 and future confirmation remain open. Neither merging code nor passing accounting checks establishes a trading advantage.

The latest [manual Binance checkpoint](../../artifacts/v2/operations-20261201-0203/checkpoint.json), December 1 at 02:03 UTC, succeeded with 4,605 observations and five missed slots, zero prediction batches/fills. Missed slots are retained. Automatic execution after resumption is still unverified; the existing schedule is unchanged.
