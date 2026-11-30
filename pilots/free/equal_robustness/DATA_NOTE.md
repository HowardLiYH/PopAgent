# SOL funding cadence: documented validation exception

Recorded before any SOL forecast or performance was computed. The first primary run completed BTC and ETH internally, then stopped on SOL data validation before writing summary results. The performance rule, comparison family, periods and original protocol are unchanged.

There is exactly one interval mismatch in the SOL archive: **2022-11-10 04:00 UTC** has a four-hour gap from the previous settlement, while its `funding_interval_hours` field is already 2. Subsequent settlements are at 06:00 and 08:00. The recorded 04:00 rate is -0.02. This is a change in the settlement schedule, not a reason to invent a 02:00 payment.

[Binance's contemporaneous announcement](https://www.binance.com/en/support/announcement/detail/e8be17e1e544418490e86723d84759f0) explicitly lists settlements at November 9 20:00, November 10 00:00 and 04:00, and says further frequency adjustments may occur without another announcement. The verified November monthly ZIP supplies the subsequent two-hour events. The announcement supports the four-hour incoming gap; it does not separately confirm the exact time of the later two-hour change. A supplementary request to Binance's public funding-history endpoint returned HTTP 451, so independent REST confirmation is unavailable from this environment. No location-restriction workaround was used.

The validator permits only this exact timestamp, asset, incoming four-hour gap, preceding interval 4, current interval 2, and following two-hour gap/interval. Every other unexplained mismatch remains a hard error. The loader keeps all original timestamps, rates and interval metadata; no settlement is added, removed or interpolated. Funding cash flows use the actual recorded events, not a synthesized regular grid.

The primary feature follows the original algorithm: last known rate divided by the archive's stated interval. As an additional data-interpretation diagnostic, declared here before SOL performance, stage 3 will replace only that observation's denominator with the actual elapsed four hours. Because the 04:00 record is timestamped 04:00:00.011, it first enters the hourly known-information series at 05:00 and is superseded at 06:00. This diagnostic does not replace the frozen primary result or enter the four-test family.

The input manifest retains the exact archive SHA-256 and official checksum status. The run's data-quality output records this exception explicitly.
