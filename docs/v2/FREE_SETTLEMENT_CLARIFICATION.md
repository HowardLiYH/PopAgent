# Free settlement clarification — SF2

**Clarification complete; exact historical TradFi accounting remains blocked.** Eight fixed public archive/checksum requests used 5,641 bytes and $0. No price/mark endpoint, account, order, schedule or financial replay was used. The four June2026 archives for XAUUSDT, XAGUSDT, CLUSDT and BZUSDT are byte-identical to the prior copies: 179 rows each, with the June24 04:00UTC nominal record still absent. The existing June25 complete-suffix restriction remains.

## Published rules disagree

The [dividend FAQ](https://www.binance.com/en/support/faq/detail/7ced719b5e9a4859a1864c2fe657309f) was published April14 and revised October1,2026. The [current clearing procedures](https://bin.bnbstatic.com/static/cms/cg08ou2ak0tn7mcplvfg/file/a86691f40d8155992c622715ce727d608d7f972ebb93ce90fa0106830e8a0a36.pdf), Procedure73A (PDF pages27–28), state different expressions. The separately linked prior PDF has the same expressions. Actual receipt is December1; neither receipt nor a current document proves which rule applied to a particular historical event. PDF page27 was rendered and visually checked against extracted text.

M denotes the source's mark-price variable, D its dividend amount and r its additional-share ratio. The table transcribes mathematical expressions, preserving signs and denominators; it does **not** assert that both sources use identical conventions or convert a clearing expression into an observed API rate.

| Dividend | FAQ expression | Clearing73A expression | At M=100,D=1,r=0.1: FAQ / clearing |
|---|---|---|---|
| Cash | −D/M | D/(M−D) | −0.01 / +0.010101… |
| Stock | −r/(1+r) | −r | −0.090909… / −0.1 |
| Combined | −(D/M+r)/(1+r) | D/(M−D)×r | −0.1 / +0.0010101… |

Schedules also differ. On the prior US calendar date, the FAQ starts hourly funding at16:00ET and reduce-only at19:30; the clearing procedure uses10:00 and16:00. Both place special funding after regular20:00 settlement. The FAQ restores the interval at20:01 that evening; the procedure restores it at10:00 on the ex-date and lifts reduce-only after payment. ET uses America/New_York, not a constant UTC offset. Clearing Procedure76 allows up to15seconds settlement tolerance, so a nominal boundary alone does not establish the position actually settled. ETF estimates/exclusions and no true-up also require event-specific records.

Do not choose a rule by profitability, silently assume a typo, apply today's schedule to old events, or infer event types from a rate sign or nearby timestamp. A dated authoritative reconciliation and applicable notice/event record are needed. This new finding qualifies the earlier [C2 explanation](FULL_SETTLEMENT_READINESS.md); the preserved C2 report's dividend identity is conditional, not a universally verified historical rule.

## Conditional mathematics and implementation

For a verified **linear** underlying quantity q immediately before an event, its actual settlement reference M and a rate f with confirmed positive-long-pays convention, cashflow is −qMf. If that event independently establishes the FAQ cash rate f=−D/M, substitution gives −qM(−D/M)=qD because M cancels. That is a useful accounting identity; it does not establish f or M from an incomplete archive. Do not additionally book a cash-equity dividend. Contracts, quanto conversions and collateral currencies cannot be substituted for underlying quantity without verified conversion rules.

The additive diagnostic requires actual event timing, a positive actual-event mark, rate convention, Regular/Special classification, currency, underlying quantity, source hash, verified rights and resolved rules effective at the event. Unknown history is not flat exposure. It rejects ambiguous same-time fills, keeps distinct regular/special events, deduplicates only identical event identities and rejects conflicts. Six focused tests cover formula disagreement, DST, long/short cashflows, missing references/rights/rules, future mutations and request-manifest tampering. Existing XP accounting and scientific results are unchanged.

## Actual source result and remaining decision

The old15,060-event input remains hash-identical. All9,039 TradFi events still lack exact references and verified classification. The refreshed schema still provides only calc_time, funding_interval_hours and last_funding_rate. Its four known gaps and ten same-hour equity/ETF pairs remain unresolved. Zero rows earn exact TradFi eligibility. A documented markPrice/rateType API schema does not establish historical content or permission to reuse vendor-derived marks; no such endpoint was requested.

Next dependency: lawful historical settlement-reference/type access and dated rule/notice reconciliation for these named windows. This cannot be resolved by a VPN, a guessed formula, a free public candle or a synthetic test. Independent price-only/proxy results retain their narrower labels. No old study is reopened.

## Evidence and reproduction

[Results](../../artifacts/v2/free-settlement-001/results.json), [request ledger](../../artifacts/v2/free-settlement-001/requests.json), [verification](../../artifacts/v2/free-settlement-001/verification.json), [archive manifest](../../artifacts/v2/free-settlement-001/archive.json) and [fresh restore](../../artifacts/v2/free-settlement-001/restore.json). **267 V2 tests pass**, lint/format pass; all1,641 protected files match. Canonical73/126 remains unchanged.

After restoring the local bundle, run `PYTHONPATH=. python tools/v2/audit_free_settlement.py --output .evidence/owner-settlement-audit` with a new output directory. It performs no network access or fitting. Complete source PDFs, receipts, archive inputs, code and tests remain locally archived; only small permitted summaries/manifests are published. Local archives are not a remote backup.

SF1 merged [PR47](https://github.com/HowardLiYH/PopAgent/pull/47) at a4c6b42 after both CI runs passed. Schedules/loggers/live trading remain disabled.
