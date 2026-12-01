# XC3 — free backtest readiness and next procedure

**Continue with free native-price engineering; do not buy data yet.** We now have
verified contract identities and a complete matched September 2026 price panel.
BTC also has matched settlement funding records with marks. A five-contract
financial replay still needs TradFi funding-event/mark clarification. No strategy
has earned promotion and no new profitability result was produced by XC.

## Deliverables and decision

| Question | Finding | Practical consequence |
|---|---|---|
| Which instruments are these? | BTC, spot gold/silver per troy ounce, one NVIDIA share, one SPY ETF share; all native linear USDT perps | No synthetic cash-equity or COMEX-future substitution |
| Is free matched price history real? | Five × 720 hourly bars for September, no gaps; ten archive checksums pass | Ready for a retrospective engineering panel |
| Is funding history usable? | 640 archive records; 90 BTC events match REST exactly | BTC accounting inputs usable for this month; equity special-event identity and all TradFi settlement marks remain incomplete |
| Are historical rules complete? | Initial specs and several dated amendments recovered | Gold's conflicting maximum-order rows, exact historical restrictions/fees/margins and availability still limit claims |
| Are use rights established? | Native exchange records support the scoped non-commercial audit; vendor-data restrictions are explicit | Do not equate the native archive permission with a right to use/redistribute TradFi vendor or index/mark data |
| Is this enough to establish skill? | 30 dates; no outcomes/forecasts/PnL or precision analysis | No efficacy, power, portfolio or capacity conclusion |
| Must we spend money now? | No cost incurred; useful engineering remains possible | Spend **$0**; unresolved facts are not a reason to purchase speculatively |

[Contract/rule evidence](CONTRACT_RULES_XC.md) and [history audit](HISTORY_AUDIT_XC.md)
contain exact references, data provenance, limitations and offline reproduction.
The monthly source supplies retrospective records; it does not supply original
publication/receipt clocks. A backtest can explicitly model delayed availability
and revisions, but must not call those assumptions observed point-in-time evidence.

## Minimal next implementation, without paying

1. **Build an engineering-only five-instrument panel from the retained sample.**
   Preserve native prices, underlying units, settlement currency, source hashes and
   original timestamps. Keep bars separate from funding events. Join on an explicit
   decision clock with a fixed bar delay; retain the delay as an assumption. Preserve
   both events within an hour and keep unknown event types unknown. This is a new
   implementation step, not completed by the audit scripts.
2. **Validate the existing proposed risk target before any efficacy run.** The
   [XA draft](CROSS_ASSET_EXPERT_PROTOCOL_DRAFT.md) proposes next-24-hour native
   trade-price variance, own-history versus a fixed cross-asset input group, matched
   capacity and positive forecasts. Build target/lag/maturity fixtures first. Do not
   fit or rank new models on this inspected month and call the result confirmation.
3. **Finish a bounded study protocol before broader history acquisition.** Specify
   features, comparator, loss, SESOI, dependence-aware uncertainty/power, fees where
   applicable, timing sensitivity, sample, search budget and stopping rule. Plan on
   development evidence only. Overlapping hourly targets and five assets do not
   turn 30 dates into 3,600 independent samples. If precision is inadequate, defer
   efficacy before opening a primary window; do not select a promising subperiod.
4. **Keep the financial track separate.** A September BTC accounting replay can be
   specified with the retained price/funding inputs and explicit modeled fees,
   slippage, position limits and event ordering. For all five contracts, first resolve
   the settlement mark and event-type prerequisites below. Reconcile each cashflow
   independently before evaluating a strategy. Preserve the closed earlier model
   findings rather than silently reopening them.

A historical L2 tape is not required for every low-frequency bar simulation.
Explicit cost/slippage sensitivities and conservative fills can support a clearly
labeled approximate study. They cannot establish executable capacity or reproduce
Binance's actual liquidation/margin mechanics. Similarly, an unlevered simulation
can impose its own declared risk constraints; it must not present them as recovered
historical exchange rules. These distinctions keep the next free step feasible
without overstating what it establishes.

## Exact remaining clarifications

| Missing fact | Why it matters | Free next route / closure evidence |
|---|---|---|
| Permitted internal-research use of **Binance-computed** TradFi settlement marks, separately from vendor constituent prices | Required for `-q * mark * rate`; native close substitution would change funding cashflows | Written public terms or an authorized provider clarification that distinguishes these categories; no blanket vendor license inferred |
| NVDA/SPY event classification and complete special-funding stream | September archives preserve extra events but omit type and settlement mark | After source-use clarification, a frozen bounded public funding API comparison of the same dates, keyed by full timestamp and type, preserving ordinary/special sequence |
| Point-in-time corporate notices and ETF estimated distributions | Current FAQ/actual cash ETF dividends cannot reconstruct what the perp knew/paid | Dated native-perp notice/event archive, version and original availability; bStock announcements do not satisfy this |
| Gold maximum-order amendment ambiguity / historical trading restrictions | October 30 PDF contains conflicting June 2 entries; later current filters do not resolve them retrospectively | Corrected official notice or provider explanation with effective timestamps; only required for claims that depend on that exact historical maximum |
| Historical availability and revisions | A historical close is not a receipt timestamp | Exact source vintages where available; otherwise a clearly bounded retrospective estimand with declared lag/revision assumptions and sensitivity |
| Statistical precision / broader coverage | A month of engineering data cannot certify the cross-asset hypothesis | Preregister a development-planning calculation and request budget before expanding data or opening any primary sample |

These are concrete prerequisites, not a recommendation to pay. Provider questions
are documented here and **have not been sent**. No messages or account access were
authorized. Some history may remain unavailable even with payment.

```mermaid
flowchart TD
    Units["DONE: exact native contracts and units"] --> Panel["DONE: matched September price history"]
    Panel --> Engineer["NEXT: causal panel and target fixtures"]
    Engineer --> Protocol["Freeze hypothesis, precision and budgets"]
    Protocol --> Risk["Later: authorized risk-forecast study"]
    Panel --> Funding["PARTIAL: ordinary and special funding"]
    Funding --> Rights["Clarify TradFi marks and event identity"]
    Rights --> Ledger["Reconcile settlement cashflows"]
    Ledger --> Finance["Later: cost and risk matched financial test"]
    Risk --> Finance
```

## Closed package and operational state

- [x] XC0 reconciled main and established fresh bounds.
- [x] XC1 resolved contract identities and recorded dated rules/unknowns.
- [x] XC2 completed the frozen free history audit and offline checks.
- [x] XC3 published this decision and updated README, progress and gates.

XC acquisition is closed: **21 requests, 188,096 bytes, $0**. Seven source PDFs
add 2,128,863 documentation bytes, separate from the market budget; web/connector
documentation transfers expose no byte count. Prior XA remains closed at 15 requests
and 1,507,068 bytes. Combined market total: 36 requests / 1,695,164 bytes / $0.

Eight source/accounting edge cases, the exact offline audit rerun, Markdown links,
artifact-size policy and the 1,307-file protected inventory pass. Canonical master
progress remains **66/126**; XC audit completion is separate from implementation
and scientific acceptance. Prior negative results, source locks, reserved January–
March 2027 outcomes and MPP primary remain unchanged. No core code or pilot runner
was changed. No schedules were created/resumed; local app automation configurations
remain absent. The separate collector was not modified.

Each stage is published and merged after CI under standing user authorization.
Integration evidence is in the [XC checkpoint artifact](../../artifacts/v2/xc-checkpoint-001/checkpoint.json).
**Stop here:** the next implementation/study is described, not initiated by this
clarification package. No paid access, future automation or use of leftover request
quota is implied.
