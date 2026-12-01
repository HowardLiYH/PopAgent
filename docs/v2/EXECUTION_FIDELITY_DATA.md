# EF1: free native crypto mark history

**PASS for the frozen hourly research benchmark.** All78 fixed requests succeeded,780,188 received bytes,$0; no retries or redirects. The first six requests validated the retained December2024 probe before the remaining72.39 ZIPs and39 provider SHA256 checksums cover BTCUSDT/ETHUSDT/SOLUSDT, December2024–December2025. Checksums, ZIP CRC, exact CSV member/schema, ordered millisecond timestamps and positive consistent OHLC all pass.

Each asset has9,504 raw hourly marks (8,760 in2025 plus744 presample December rows). The frozen replay needs8,762 valuation boundaries per asset, from December31,2024 23:00UTC through January1,2026 00:00UTC inclusive; **none is missing**. All required native trade closes match, and3,285 existing ordinary funding events (1,095 per asset) retain actual settlement references and classifications. Those funding marks remain distinct from hourly marks.

Mark-bar volume/count placeholders are documented as ignored; they are not executable liquidity. Historical availability is modeled at bar boundary+5minutes. Actual December1,2026 retrieval timestamps and source versions remain separate; no claim of observed2025 arrival or exact intrahour mark path. Future decisions cannot read later closes. No trade-price fallback fills a missing mark.

[Inputs/coverage](../../artifacts/v2/ef1-marks-001/inputs.json) includes original source hashes and all13 byte-identical365-row decision tapes. Only existing frozen forecasts/weights, directions and research rules will enter EF2/EF3. Current exchange filters or fee tiers do not establish historical rules; the old explicitly supplied tick/step, fee/slippage and reserve assumptions remain unchanged. Full execution capacity and liquidation fidelity are not certified.

[Source rights](EXECUTION_FIDELITY_PLAN.md) and [attribution](../../artifacts/v2/ef1-marks-001/DATA_LICENSE.md) restrict this scope to native crypto historical personal research. No TradFi mark/index, private account, live/test order, provider message, logger, schedule or collector change was made. The market batch is **closed at78requests**; no unused quota or more data is needed for this benchmark.

**275 V2 tests pass**, Ruff lint/format pass. Four new tests cover source identity, complete grids, invalid OHLC/nonfinite data, missing marks, two clocks, future invariance and manifest tampering. All1,687 protected files match. Canonical74/126 unchanged; the new evidence advances D05/P70/P86 only within the named scope.

Complete local evidence: [archive manifest](../../artifacts/v2/ef1-marks-001/archive.json), [fresh restore](../../artifacts/v2/ef1-marks-001/restore.json), [request ledger](../../artifacts/v2/ef1-marks-001/requests.json). Restore into a fresh directory and run `PYTHONPATH=. python tools/v2/audit_ef_inputs.py --output .evidence/owner-ef-inputs` inside a Git checkout. Original payloads and old benchmark inputs are locally retained; no remote raw-data backup is implied.

EF0 merged [PR50](https://github.com/HowardLiYH/PopAgent/pull/50) at ce8b5f5 after CI46735790643/46735743383 passed.
