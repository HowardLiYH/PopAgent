# Frozen 2025 crypto execution-fidelity results

All 13 preregistered rows; existing model weights reused without fitting. Returns are exploratory and conditional on research execution assumptions.

![All equity comparisons](equity.png)

| Policy | Risk | Cost | Original trade return | Same fills, marks | Mark-sized return | Hourly drawdown | Fills |
|---|---|---:|---:|---:|---:|---:|---:|
| P0 | cash | 1× | 0.0000% | 0.0000% | 0.0000% | 0.0000% | 0 |
| P1 | R0 | 1× | -0.6201% | -0.6203% | -0.6182% | -9.9444% | 1061 |
| P1 | R0 | 2× | -0.7425% | -0.7427% | -0.7407% | -9.9562% | 1062 |
| P1 | R1 | 1× | -2.0705% | -2.0708% | -2.0706% | -10.4140% | 1085 |
| P1 | R1 | 2× | -2.6530% | -2.6533% | -2.6531% | -10.5265% | 1084 |
| P1 | R2 | 1× | -2.0705% | -2.0708% | -2.0706% | -10.4140% | 1085 |
| P1 | R2 | 2× | -2.6530% | -2.6533% | -2.6531% | -10.5265% | 1084 |
| P2 | R0 | 1× | 3.9768% | 3.9770% | 3.9762% | -7.6088% | 1064 |
| P2 | R0 | 2× | 2.9326% | 2.9328% | 2.9327% | -7.9208% | 1065 |
| P2 | R1 | 1× | 4.2118% | 4.2120% | 4.2116% | -6.9702% | 1089 |
| P2 | R1 | 2× | 2.7086% | 2.7089% | 2.7087% | -7.2390% | 1089 |
| P2 | R2 | 1× | 4.2118% | 4.2120% | 4.2116% | -6.9702% | 1089 |
| P2 | R2 | 2× | 2.7086% | 2.7089% | 2.7087% | -7.2390% | 1089 |

Cost and accounting components (USDT; initial cash 10,000). Gross price P&L is a mechanical same-fill reference-price decomposition, not a no-cost trading strategy.

| Policy / risk / cost | Gross price P&L | Slippage | Fees | Funding | Final equity |
|---|---:|---:|---:|---:|---:|
| P0 / cash / 1× | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 10000.0000 |
| P1 / R0 / 1× | 34.0416 | 2.0749 | 10.3746 | -83.4122 | 9938.1800 |
| P1 / R0 / 2× | 34.1708 | 4.1478 | 20.7393 | -83.3543 | 9925.9294 |
| P1 / R1 / 1× | -66.7199 | 9.9586 | 49.7932 | -80.5867 | 9792.9415 |
| P1 / R1 / 2× | -65.8169 | 19.8582 | 99.2914 | -80.3483 | 9734.6852 |
| P1 / R2 / 1× | -66.7199 | 9.9586 | 49.7932 | -80.5867 | 9792.9415 |
| P1 / R2 / 2× | -65.8169 | 19.8582 | 99.2914 | -80.3483 | 9734.6852 |
| P2 / R0 / 1× | 529.0594 | 16.6747 | 83.3735 | -31.3951 | 10397.6161 |
| P2 / R0 / 2× | 523.6902 | 33.1847 | 165.9228 | -31.3155 | 10293.2672 |
| P2 / R1 / 1× | 594.8138 | 24.1203 | 120.6012 | -28.9356 | 10421.1567 |
| P2 / R1 / 2× | 587.0629 | 47.8952 | 239.4752 | -28.8266 | 10270.8659 |
| P2 / R2 / 1× | 594.8138 | 24.1203 | 120.6012 | -28.9356 | 10421.1567 |
| P2 / R2 / 2× | 587.0629 | 47.8952 | 239.4752 | -28.8266 | 10270.8659 |

Final equity = 10,000 + gross price P&L − slippage − fees + funding. Open inventory remains marked at the end; no terminal liquidation is assumed.

The original-fill comparison isolates valuation. The mark-sized comparison reuses the same daily model weights but allows changed quantities, admission and funding. Double-cost strategy paths may also differ; the JSON retains an additional identical-fill cost stress.

Full decision, funding, fill CSV, state and command traces are retained in the local evidence bundle. Public JSON includes every case, cost component, rejection count, reconciliation error and terminal position. [Interpretation and limitations](../../../docs/v2/EXECUTION_FIDELITY_RESULTS.md).
