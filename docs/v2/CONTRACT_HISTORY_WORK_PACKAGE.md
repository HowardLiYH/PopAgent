# Contract/history clarification — XC, December 1, 2026

The user explicitly authorized free clarification for BTC, gold, silver, NVDA and
SPY, with each stage pushed/merged and scheduled tasks kept cancelled. This is a
new bounded continuation of the closed [XA checkpoint](CROSS_ASSET_CHECKPOINT.md).
It does not reopen XA's unused request budget or authorize provider messages.

## Scope and checklist

- [x] XC0: reconcile main `b12a9ab396b67eb920ae0ebb07378a3ffebff824`, successful
  [CI](https://github.com/HowardLiYH/PopAgent/actions/runs/46588181439), no open PRs,
  unchanged research workspace and absent app automation configurations.
- [x] XC1: clarify exact units/reference identities, listing dates, funding and
  corporate/session rule versions using primary public sources; preserve unknowns.
- [x] XC2: clarify historical source permissions, ordinary/special funding semantics,
  coverage and availability; perform only eligible bounded free schema/coverage checks.
- [x] XC3: publish a concrete backtest-readiness decision, remaining prerequisites,
  source ledger and next procedure; update README/progress/gates and stop.

Candidates are exactly `BTCUSDT`, `XAUUSDT`, `XAGUSDT`, `NVDAUSDT`, `SPYUSDT` on
Binance USDⓈ-M. Reuse cached XA metadata and the October 1 native-bar sample first.
Documentary searches can proceed independently of market history acquisition.
No inference that a ticker, current specification or successful HTTP response
establishes historical coverage, legal trading eligibility or forecast skill.

## Limits and continuation

The fresh XC market-data batch is conservatively bounded to **25 requests including
failures/retries, 50,000,000 received bytes, $0**, with no automatic retries or broad
pagination. Each execution phase <=45 minutes. Ordinary documentation reads are
separate and recorded; web/connector transfer bytes may be unavailable. Freeze
any sample's dates/endpoints and intended use before downloading, independently
of returns. Stop the affected path on denied access, unclear required permission,
charge or reserved-period conflict. No bypass or requester-pays LIST/HEAD/GET.

No accounts, credentials, orders, paid data, messages to providers, collectors,
schedules, core-model/optimizer changes, efficacy fitting or confirmation opening.
A full financial backtest needs its own eligible data/accounting/protocol; completing
clarification does not certify it. Synthetic arithmetic and source-schema/coverage
audits are allowed. The existing three-asset code, source locks, prior reports,
master denominator, disabled January–March 2027 reservation and unused MPP primary
seeds remain unchanged. Separate running collector operation is untouched.

Publish reviewable stages under standing merge authority after required CI. Keep
new evidence in distinct `artifacts/v2/xc-*` runs within the existing size policy;
raw sources stay ignored locally with provenance and any applicable data notice.
No human PR-review queue is introduced. A blocker may close a clarification task
with a precise missing fact rather than justify another speculative experiment.

## Closed disposition

[Final readiness](BACKTEST_READINESS_XC.md): native-price engineering panel ready; full five-contract financial replay incomplete. Batch closed at 21 requests / 188,096 bytes / $0. All schedules remain cancelled. Next implementation/study is a separate work package; no unused-budget acquisition.
