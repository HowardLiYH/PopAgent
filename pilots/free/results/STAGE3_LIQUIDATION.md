# Stage 3: free liquidation-data feasibility

**Decision: usable for aggregate map prototypes and label engineering; not ready for the proposed daily predictive backtest. No paid access was used.**

The audit downloaded every one of the 13 position snapshots in the public Hugging Face subset, plus the December 2025 and November 2026 liquidation files. November is partial through November 17. Total download: 201,689,265 bytes (201.69 MB); provider/API/cloud spend: $0. All 15 files match the provider's published LFS SHA-256 hashes. Dataset revision is pinned to `6b40203b4363771c26d4b1ecfda7dca92263e3d4` in the runnable script and manifest.

Source: [Hydromancer Reservoir public dataset](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir/tree/6b40203b4363771c26d4b1ecfda7dca92263e3d4). Data and derived aggregate maps are attributed to Hydromancer under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Wallet-level inputs remain local and are not committed.

## What was validated

The position files contain 3,810,195 rows across dates (repeated accounts are not independent observations). The audit tests BTC, ETH and SOL separately on all 13 dates, producing 39 asset/date quality records. No duplicate user/market rows were found in any snapshot. Selected assets have finite sizes/notionals, positive entry prices and balanced long/short quantities: the largest relative imbalance is 2.61e-16. This is internal consistency, not independent confirmation against historical exchange open interest.

Liquidation-price coverage, weighted by gross position notional:

| Asset | Lowest coverage | Median coverage | Highest coverage |
|---|---:|---:|---:|
| BTC | 91.47% | 95.35% | 97.45% |
| ETH | 87.18% | 95.98% | 98.54% |
| SOL | 74.10% | 85.79% | 91.72% |

Null thresholds are retained as missing; they are not assumed to mean zero risk. Cross-margin liquidation estimates depend on other positions, collateral and changing account state. A price crossing today's estimate does not guarantee a later liquidation. A conservative study must preserve coverage indicators and distinguish price hits from realized liquidations.

The audit generates 1,170 prototype map bins: 13 dates × 3 assets × 2 sides × 15 relative-price bins. `liquidation_prototype_maps.csv` contains USD notional per bin, not a normalized density. Every map conserves the included notional. Marks are inferred from position notional divided by absolute size; they are not independently sampled oracle/mark prices. One BTC threshold on November 17 lies on the unexpected side of its inferred mark, representing about 0.000082% of that snapshot's BTC gross notional. It is flagged, not silently removed or called a confirmed exchange error.

The two liquidation files contain 306,488 BTC/ETH/SOL fill rows. The inspected records have positive finite price/size, true liquidation flags, and no duplicate account/trade identifiers within each file and asset. December BTC alone has 87,715 fills but 5,512 distinct timestamps and 39,724 account/timestamp groups. None of those is automatically a count of independent cascades. A study must freeze its event-grouping and quiet-period definitions before model fitting.

## Why the daily study is not ready

- The position subset has 13 dates, median spacing 30.5 days, and zero consecutive daily pairs. It does not provide the approximately 435 daily maps suggested in the earlier review.
- None of the 13 position schemas or inspected file metadata supplies an exact snapshot/block timestamp. A date in a filename is not an executable historical information cutoff.
- We did not independently establish original publication times, revision provenance, or agreement with historical exchange OI. Later file reconstruction is not automatically leakage, but these questions remain unresolved.
- The provider advertises fuller daily history separately on requester-pays S3. We made no authenticated/billed requests and did not assume AWS allowances make them strictly free.
- Liquidation labels are available, but pairing them with monthly maps cannot establish a robust daily or intraday predictive effect. Pooling correlated assets does not create independent dates.

## Next free gate

Obtain public daily exports with original block timestamps and a documented reconstruction/availability policy, or collect a prospective public feed with actual arrival times. Then reconcile one-sided position totals with independent venue OI, retain missingness indicators, define labels, and freeze a chronological evaluation against distance/volatility/market-state controls. No paid data, advanced Hawkes model, or full trading platform is justified by the current evidence.

A lack of a usable daily series is a data-feasibility limitation, not evidence that liquidation maps have no predictive value. The current subset is still useful for parser validation, units, map construction, cross-margin sensitivity and event-label engineering.

Reproduce with `python pilots/free/liquidation_feasibility.py`. See `liquidation_manifest.json`, `liquidation_schemas.json`, `liquidation_snapshot_quality.csv`, `liquidation_label_quality.json`, `liquidation_prototype_maps.csv` and `liquidation_gate.json`. No paid or account-authenticated service is needed for this audit.
