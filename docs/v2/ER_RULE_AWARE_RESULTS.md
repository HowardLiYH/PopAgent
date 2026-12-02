# ER rule-aware results — frozen BTC/ETH/SOL 2025 comparison

**All 13 original cases are retained under both B and C.** A is the unchanged
EF reference. B uses dated minimum rules plus explicitly inherited unknown-field
assumptions; C applies December 2026 metadata counterfactually to 2025. None is
complete historical exchange certification. Models, weights, initial 10,000 USDT,
daily decisions, 5/10 bps fees and 1/2 bps slippage are unchanged.

| Case | A return % | B return % | C return % | B fills | C fills |
|---|---:|---:|---:|---:|---:|
| P0/cash/c1 | +0.0000 | +0.0000 | +0.0000 | 0 | 0 |
| P1/R0/c1 | -0.6182 | -0.5686 | -0.6380 | 411 | 417 |
| P1/R0/c2 | -0.7407 | -0.6514 | -0.7208 | 411 | 413 |
| P1/R1/c1 | -2.0706 | -2.2554 | -1.8323 | 747 | 801 |
| P1/R1/c2 | -2.6531 | -2.7443 | -2.2145 | 746 | 807 |
| P1/R2/c1 | -2.0706 | -2.2554 | -1.8323 | 747 | 801 |
| P1/R2/c2 | -2.6531 | -2.7443 | -2.2145 | 746 | 807 |
| P2/R0/c1 | +3.9762 | +3.8158 | +4.0562 | 512 | 525 |
| P2/R0/c2 | +2.9327 | +2.8220 | +3.1205 | 512 | 531 |
| P2/R1/c1 | +4.2116 | +4.5638 | +4.5787 | 806 | 852 |
| P2/R1/c2 | +2.7087 | +3.2181 | +3.1211 | 804 | 858 |
| P2/R2/c1 | +4.2116 | +4.5638 | +4.5787 | 806 | 852 |
| P2/R2/c2 | +2.7087 | +3.2181 | +3.1211 | 804 | 858 |

Cash remains zero; every long-only case loses money. Directional cases remain
positive under these scenarios, but unchanged historical data cannot supply an
independent efficacy test. R1 and R2 remain duplicate mature-crypto controls.
Changing an order rule changes later holdings, funding, costs and sizing; these
are newly evolved accounts, not old fills filtered after the fact.

## Execution and tracking

| Scenario | Attempted adjustments | Rounded attempts | Rule rejected | Risk rejected | Admitted orders | Fills | Expired |
|---|---:|---:|---:|---:|---:|---:|---:|
| B | 13140 | 13140 | 5068 | 6 | 8066 | 8052 | 14 |
| C | 13140 | 13140 | 4606 | 12 | 8522 | 8522 | 0 |

Attempts count nonzero desired deltas where rule and mark are assessable. Rounded
attempts can also be rejected; these are overlapping diagnostics, not a partition.
No-op, rejection reasons, desired/rounded/admitted/filled/residual quantities,
per-decision tracking errors and all hourly gross/net/cash observations are in
the complete archived case tables. Public result JSON includes every aggregate,
fees, slippage, funding, terminal positions, drawdown, daily volatility and per-asset PnL.
Tracking notional uses the original decision mark and actual inventory after expiry;
it is a target-following diagnostic, not a risk-adjusted utility statistic.

## Full cost and risk components

| Scenario/case | Fees USDT | Slippage USDT | Funding USDT | Max drawdown % | Daily-vol annualized | Mean gross | Mean tracking notional USDT |
|---|---:|---:|---:|---:|---:|---:|---:|
| B/P0/cash/c1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.000000 | 0.000000 | 0.0000 |
| B/P1/R0/c1 | 7.0392 | 1.4078 | -82.7066 | -9.9645 | 0.109482 | 0.192740 | 18.9451 |
| B/P1/R0/c2 | 14.0721 | 2.8143 | -82.6677 | -9.9718 | 0.109485 | 0.192744 | 18.9347 |
| B/P1/R1/c1 | 43.1857 | 8.6371 | -80.5701 | -10.7252 | 0.106294 | 0.191836 | 14.8930 |
| B/P1/R1/c2 | 86.0906 | 17.2180 | -80.3710 | -10.7909 | 0.106304 | 0.191917 | 15.0534 |
| B/P1/R2/c1 | 43.1857 | 8.6371 | -80.5701 | -10.7252 | 0.106294 | 0.191836 | 14.8930 |
| B/P1/R2/c2 | 86.0906 | 17.2180 | -80.3710 | -10.7909 | 0.106304 | 0.191917 | 15.0534 |
| B/P2/R0/c1 | 79.3438 | 15.8688 | -31.8100 | -7.6863 | 0.108279 | 0.241906 | 19.0526 |
| B/P2/R0/c2 | 157.9422 | 31.5886 | -31.7339 | -7.9915 | 0.108294 | 0.241928 | 18.9491 |
| B/P2/R1/c1 | 115.2540 | 23.0508 | -29.0285 | -6.9813 | 0.103768 | 0.239731 | 14.3024 |
| B/P2/R1/c2 | 228.6825 | 45.7366 | -28.9382 | -7.2471 | 0.103579 | 0.239745 | 14.4136 |
| B/P2/R2/c1 | 115.2540 | 23.0508 | -29.0285 | -6.9813 | 0.103768 | 0.239731 | 14.3024 |
| B/P2/R2/c2 | 228.6825 | 45.7366 | -28.9382 | -7.2471 | 0.103579 | 0.239745 | 14.4136 |
| C/P0/cash/c1 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.000000 | 0.000000 | 0.0000 |
| C/P1/R0/c1 | 6.8517 | 1.3703 | -82.7739 | -10.0154 | 0.109861 | 0.193921 | 15.8577 |
| C/P1/R0/c2 | 13.6592 | 2.7318 | -82.7375 | -10.0250 | 0.109878 | 0.193907 | 15.8681 |
| C/P1/R1/c1 | 40.3699 | 8.0739 | -80.8984 | -10.2356 | 0.106783 | 0.192324 | 16.2031 |
| C/P1/R1/c2 | 80.6687 | 16.1336 | -80.7202 | -10.2976 | 0.106742 | 0.192367 | 16.1667 |
| C/P1/R2/c1 | 40.3699 | 8.0739 | -80.8984 | -10.2356 | 0.106783 | 0.192324 | 16.2031 |
| C/P1/R2/c2 | 80.6687 | 16.1336 | -80.7202 | -10.2976 | 0.106742 | 0.192367 | 16.1667 |
| C/P2/R0/c1 | 78.7345 | 15.7469 | -31.9931 | -7.7973 | 0.108187 | 0.242895 | 17.3622 |
| C/P2/R0/c2 | 156.5687 | 31.3138 | -31.8934 | -8.0305 | 0.108349 | 0.243032 | 17.4667 |
| C/P2/R1/c1 | 111.0342 | 22.2069 | -29.4290 | -7.0518 | 0.104424 | 0.240641 | 16.3758 |
| C/P2/R1/c2 | 222.1980 | 44.4397 | -29.3647 | -7.2867 | 0.104391 | 0.240650 | 15.8747 |
| C/P2/R2/c1 | 111.0342 | 22.2069 | -29.4290 | -7.0518 | 0.104424 | 0.240641 | 16.3758 |
| C/P2/R2/c2 | 222.1980 | 44.4397 | -29.3647 | -7.2867 | 0.104391 | 0.240650 | 15.8747 |

## Fixed-fill fee sensitivity, separate from re-admission

This diagnostic doubles only fees on c1 fills; quantities, prices and funding
stay fixed. Full c2 also doubles slippage and evolves its own inventory.

| Scenario/case | c1 return % | Same fills, double fees only % | Full c2 return % |
|---|---:|---:|---:|
| B/P1/R0 | -0.5686 | -0.6390 | -0.6514 |
| B/P1/R1 | -2.2554 | -2.6872 | -2.7443 |
| B/P1/R2 | -2.2554 | -2.6872 | -2.7443 |
| B/P2/R0 | +3.8158 | +3.0224 | +2.8220 |
| B/P2/R1 | +4.5638 | +3.4113 | +3.2181 |
| B/P2/R2 | +4.5638 | +3.4113 | +3.2181 |
| C/P1/R0 | -0.6380 | -0.7065 | -0.7208 |
| C/P1/R1 | -1.8323 | -2.2360 | -2.2145 |
| C/P1/R2 | -1.8323 | -2.2360 | -2.2145 |
| C/P2/R0 | +4.0562 | +3.2689 | +3.1205 |
| C/P2/R1 | +4.5787 | +3.4683 | +3.1211 |
| C/P2/R2 | +4.5787 | +3.4683 | +3.1211 |

## Asset attribution for every directional case

| Scenario/case | BTC net USDT | ETH net USDT | SOL net USDT |
|---|---:|---:|---:|
| B/P2/R0/c1 | +329.5408 | +676.0302 | -623.9877 |
| B/P2/R0/c2 | +287.7206 | +649.3951 | -654.9170 |
| B/P2/R1/c1 | +280.2308 | +537.8010 | -361.6521 |
| B/P2/R1/c2 | +229.7577 | +497.6458 | -405.5966 |
| B/P2/R2/c1 | +280.2308 | +537.8010 | -361.6521 |
| B/P2/R2/c2 | +229.7577 | +497.6458 | -405.5966 |
| C/P2/R0/c1 | +347.1115 | +676.3299 | -617.8165 |
| C/P2/R0/c2 | +312.1806 | +647.5536 | -647.6890 |
| C/P2/R1/c1 | +304.6779 | +538.5184 | -385.3276 |
| C/P2/R1/c2 | +244.9290 | +499.6829 | -432.5008 |
| C/P2/R2/c1 | +304.6779 | +538.5184 | -385.3276 |
| C/P2/R2/c2 | +244.9290 | +499.6829 | -432.5008 |

Positive portfolio returns do not imply a positive contribution from each asset.
Attribution is the independent inventory cashbook including fees and funding;
terminal holdings remain marked rather than artificially liquidated.

## Claims and remaining gates

The positive directional result survives the tested order-minimum scenarios.
This is useful execution-sensitivity evidence. It does not demonstrate alpha,
causal incremental HAR skill, capacity, or actual historical eligibility.
Fees/slippage are assumptions; B has unknown historical filters, C is current-only,
hourly admission marks are modeled proxies and fills assume full quantity at the
later native open plus slippage. Intrahour depth, impact, maintenance and liquidation
remain unverified. Do not select a rule or model from these inspected returns.
P70/P86/S16 remain incomplete; no schedule, account or trading is enabled.

[B results](../../artifacts/v2/er2-B-001/results.json) · [C results](../../artifacts/v2/er2-C-001/results.json) ·
[Frozen protocol](ER_EXECUTION_PLAN.md) · [Archive/backup procedure](ER_BACKUP_AND_REPRODUCTION.md)

## Actual restore and source reproduction

All 26 full journals and every derived field reproduce byte-for-byte from the
fresh restore, including original compressed checksums. The maximum independent
cashbook discrepancy is 9.5e-35, below the frozen 1e-18 tolerance. The 47,743,800-byte
archive restores 327 ordinary files totaling 49,030,893 bytes; 215 compressed sections
retain all case content. See the [reproduction receipt](../../artifacts/v2/er3-final-001/reproduction.json)
and [archive manifest](../../artifacts/v2/er3-final-001/archive.json). No case or
losing outcome was removed. This is same-agent reproducibility, not independent
human replication or market confirmation.

![All 13 reference/B/C returns](../../artifacts/v2/er3-final-001/returns.svg)
