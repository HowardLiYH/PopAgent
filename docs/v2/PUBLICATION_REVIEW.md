# Stage 5 result-log publication review

Destination: `HowardLiYH/PopAgent`, branch `codex/v2-foundation-2026-11-30`, the same verified remote used for stages 1–4.

Automatic approval review rejected compressed result uploads twice, stating that the large opaque archives were not sufficiently verified to exclude sensitive data. All decoded rows/records have now been checked. This document makes the exact pending payload reviewable.

The six CSV files contain only UTC timestamps, a fixed gate/model label, year and finite numerical historical outcomes/forecasts/weights. Every cell was validated against the allowed schema. The twelve JSON files contain public historical BTC observations, model forecasts and simulated account/order/fill/ledger/outcome records; every typed record validates and every ledger/OMS checkpoint restores. They contain no real account addresses, credentials, wallet keys, environment variables, private documents or arbitrary source archive.

| File | Bytes | SHA-256 |
|---|---:|---|
| BTCUSDT-forecasts.csv.gz | 419479 | `8681ca04e836927f34c456d311b4f9b855b630ab0bb0d2154e3344d72ade010e` |
| BTCUSDT-weights.csv.gz | 508754 | `e7c47b01f409273d6076fed9461da0f0f3f6083665d838b871a18c96249ada07` |
| ETHUSDT-forecasts.csv.gz | 420466 | `1af5ab1488e963288d8169df5fe0cae3457df4d6d717782af373630e40db3489` |
| ETHUSDT-weights.csv.gz | 513598 | `1ed02df471766fc528006d7a0000b2d0eb41595284c8fc1487cb9b3a9449eb4a` |
| SOLUSDT-forecasts.csv.gz | 428363 | `b894a8c3885d1cd9845375e67fc8af66709d4a6dcca5786a6a589f48c78f8586` |
| SOLUSDT-weights.csv.gz | 525540 | `09f65b6263ea55b7a43f0018222cdadd17b61e619a5eaf0839832fad737d759e` |
| equal-0.0002-1.json.gz | 136529 | `85f428c88898c617d1294882d1ec8391d5f13b42f5a015ab2cbf1569c71fd952` |
| equal-0.0002-7200000.json.gz | 145389 | `f996355192f677ddef324d44f27237b4c903394c9e2a7a3bd8dcff15cc00f46d` |
| equal-0.0006-1.json.gz | 136570 | `2b2071127ac81727edf3cc4b12cded27b6b4ba043dff5b70dc90dc8c7f8e5d38` |
| fixed_share-0.0002-1.json.gz | 140743 | `636962684d1714491bcf1569801c73d0db7a4cdbb79754e9a3d83bc2338d51da` |
| fixed_share-0.0002-7200000.json.gz | 149717 | `b72ffb5bff87b79e5570a88992d9eeeae9917bf0824b9c23be7f8116e504df44` |
| fixed_share-0.0006-1.json.gz | 140773 | `cb9b37bd0ce875202acf2c74158df3e5e6d804f6f795b819705d42e73a5ba971` |
| hedge-0.0002-1.json.gz | 140546 | `65fbacee2e2722de680e68b5597cb96cc9a56a2791402547ec4ecba11822db21` |
| hedge-0.0002-7200000.json.gz | 149562 | `742b47855ddc7c0aad84c629c5efeeb3baa470f1b2f1c5a4b97553fe5495aea4` |
| hedge-0.0006-1.json.gz | 140574 | `8b8368205dd55f2b2fe7b0982d11525dfd1290f941eaffe8378d1893df3c0c93` |
| no_trade-0.0002-1.json.gz | 92240 | `dfeae5e79296e99b2b19357b73d5b93b02333e34e4e94c5825dd35025817fd31` |
| no_trade-0.0002-7200000.json.gz | 92238 | `e3c4b7e743299a35bc387e56376e3b8e150904d99c059b31015e6a133c43e259` |
| no_trade-0.0006-1.json.gz | 92239 | `fc72d0be4b3b6aa6716681e5af86a6718170f8e29678bf4e15d6cbdf96169401` |

CSV counts: 4,013 forecast rows and 24,078 weight rows per asset (BTC/ETH/SOL). Dates 2025-01-01 through 2026-10-31 16:00 UTC. Weights normalize and lie in [0,1]. The integration archives cover a single BTC engineering week and are not actual exchange trades.

Total compressed size: 4373320 bytes. Plain summaries, source and tests are separately reviewable in this worktree. No hidden acquisition, account data or communications are included.
