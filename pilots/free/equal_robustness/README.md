# Equal-forecast robustness follow-up

The equal forecast average was chosen after observing the BTC pilot. This follow-up tests the same rule across BTC/ETH/SOL and additional periods, without tuning the rule to the new outcomes. See `protocol.json`, committed before the new runs.

Stages, each pushed separately:

1. Freeze the protocol and validate date alignment / joint statistical checks.
2. Acquire verified free ETH/SOL archives; publish the primary matched cross-asset and period results.
3. Publish the predeclared cost, delay, training-history and concentration checks, final report and figures.

The primary four contrasts concern ETH and SOL, using common date-block resampling and multiplicity-adjusted intervals. Earlier BTC results motivate this test and are not counted as new confirmation. An equal mean of forecasts is followed by the original trading policy; it is not an equal-weight portfolio of the assets.

All data, full forecasts, and ledger artifacts stay local. Compact results, input/source hashes, reports and code are committed. No paid data or cloud compute is used. Run with the parent pilot's requirements and Python 3.11+.
