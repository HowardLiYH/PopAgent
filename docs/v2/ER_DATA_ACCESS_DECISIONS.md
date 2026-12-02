# ER4 documentary data-access decisions — December 1, 2026

**Spend $0 now.** The most useful next source check is a narrowly authorized Binance
best-quote sample from Tardis; the strongest route to US options history is an
existing institutional OptionMetrics entitlement. Neither is acquired here. This
review uses public documentation only: no sample/market payload or HEAD, login,
WRDS query, trial, subscription, provider message or requester-pays action.
Publication dates below describe documentation, not historical data receipt.

| Source | What the documentation supports | Remaining gap | One next action |
|---|---|---|---|
| Tardis / Binance USDS-M | Historical native trades, depth and bookTicker collection; first-of-month samples without a key | Exact file availability/size/incidents, historical fee/filter completeness and permitted publication | Approve only the bounded BTC quote feasibility sample below after reviewing its use conditions |
| Tardis / Deribit | Historical options ticker/chain collection, bid/ask, IV, Greeks, OI and two clocks | Historical instrument units and complete universe; publication/as-of changes; full-chain file size | Obtain documentary confirmation of the exact chain/metadata scope and size before proposing any download |
| Official Deribit | Instrument/ticker and separate history methods are documented | Current metadata/ticker and volatility indexes do not reconstruct a historical full option chain | Request an authoritative dated field dictionary and archive route using the unsent draft |
| WRDS / OptionMetrics | IvyDB US historical daily options, including ETFs | Owner's institutional entitlement, export/publication rights, delivery/correction timing | Owner checks institution/library entitlement for SPY, QQQ and NVDA; no account use by this agent |
| Binance TradFi settlement | Existing SF2 documents and archives establish specific unresolved conflicts | Event references/types, four missing records, effective rule versions and vendor rights | Owner sends the exact SF2 clarification draft if desired |
| Reservoir | Dated free subset, minute top-20 books, daily positions and delayed daily distribution | Original version/block/release lineage and continuous causal mark/label coverage | Request original-version metadata before any new sample or requester-pays operation |

## Tardis: useful quotes, incomplete execution certification

[Binance collection documentation](https://docs.tardis.dev/historical-data-details/binance-futures)
advertises coverage from November 17, 2019 for its instruments, including depth and
native bookTicker. It describes sequence checks and REST initial snapshots, and
warns of early collection problems. This is advertised coverage, not verification
of any particular BTC/ETH/SOL 2025 file or outage-free interval. Its liquidation
stream captures only the latest liquidation per symbol per one-second window.

The [CSV schema](https://docs.tardis.dev/downloadable-csv-files/data-types) distinguishes
`book_ticker` (native best bid/offer) from `quotes` (reconstructed from L2). It provides
exchange and local arrival timestamps in microseconds; some types fall back to the
local clock when the exchange supplies none. Incremental amounts replace levels;
zero removes a level. Initialization/reset and missing-side semantics matter.
Options-chain files group all options under `OPTIONS`; a generic field named
open_interest does not establish its economic as-of time. Funding ticker fields
refer to upcoming events, not a guaranteed observed settlement rate.

[Metadata documentation](https://docs.tardis.dev/api/instruments-metadata-api)
explicitly limits complete change tracking to contract multipliers; other fields
are best effort. Maker/taker fees are illustrative, and new refreshes no longer
record their changes. Metadata access generally needs Professional/Business,
not Academic. Therefore neither a paid metadata response nor a quote sample would
close complete 2025 filter, account-fee or maintenance/liquidation history.

[Sample and subscription rules](https://docs.tardis.dev/faq/billing-and-subscriptions)
provide first-day-of-month samples without a key. The separate account-based trial
covers days 1–10 of the preceding month, so it cannot freely select the frozen
2025 benchmark. Academic is a paid quarterly/yearly CSV tier, requires a university
email and has geographic exclusions; it is not a free academic entitlement.
No discretionary discounts or custom single-date exports are offered. Quarterly
history is twelve months; a new December 2026 quarterly purchase would not cover
all of 2025. No paid plan is recommended here.

[Terms, revised October 28, 2026](https://docs.tardis.dev/legal/terms-of-service),
apply to samples too. They permit internal research and retention of lawfully
downloaded data after access ends, subject to restrictions. Raw/reformatted/event
records cannot be publicly redistributed as if open data. Defined derived research
reports may be shared under clause 9.3; clause 9.5 restricts external access to models
trained on the data, including weights. This matters for a public GitHub research
repository. Keep future raw data and learned weights private unless their specific
rights permit publication; code, hashes and permitted aggregate reports are a
separate question. This review is a source-use screen, not a claim of blanket
entitlement or an account-specific legal determination.

### Proposed next sample — NOT authorized or downloaded

- Target: one `binance-futures/book_ticker/2025/01/01/BTCUSDT.csv.gz` object on the
  documented Tardis dataset endpoint. January 1 is selected as the first sample
  day in the fixed benchmark, independently of observed returns. No date search.
- Purpose: validate schema, native-versus-local clocks, gaps, quote-side validity
  and spread distributions. It cannot validate annual capacity or full L2 impact.
- Budget proposal: $0, one payload GET, no automatic retry/redirect, 10 MB received
  compressed cap, 100 MB decompressed streaming cap, 15 minutes, 6 GB free reserve,
  50 MB total new stored evidence including complete retained failed partials,
  two archive/restore copies and reports. A declared size above cap stops before
  body; unknown size uses an enforced streaming cap. No guessed file-size claim.
- Only after complete receipt: gzip integrity, hash, ordering, timestamp units,
  missing/crossed quotes and documented incident audit. Preserve failures; publish
  only allowed summaries/hashes. ETH/SOL or L2 require a new exact bounded manifest.
- The first-of-month policy is documented; this exact object and byte size are
  unverified. A sample failure is a feasibility result, not permission to enlarge
  the download, try different dates or buy access.

## Deribit: historical chains are different from an index

[Tardis Deribit coverage](https://docs.tardis.dev/historical-data-details/deribit)
advertises all instruments from March 30, 2019 and ticker/Greek collection from
October 1, 2019. It describes captured exchange messages with arrival clocks and
book sequence checks. Options-chain CSVs are a plausible full-chain route, but a
2025 file's completeness, product-family metadata, units and size still need
verification; an index series does not replace strike/expiry-level chains.

The official [method index](https://docs.deribit.com/_llms/production/api-reference/json-rpc-api.txt)
separates current instrument/ticker/order-book methods from mark-price, trade,
funding and volatility-index history. Public documentation alone does not promise
an arbitrary historical full chain with archived OI/Greeks and instrument versions.
Specific method-page reads were inaccessible in this review; no live endpoint was
queried to work around that. Current option metadata cannot certify old multipliers,
premium denomination, derivative basis, exact expirations or OI units.

The [official changelog](https://docs.deribit.com/changelogs/jsonrpc) is particularly
important: November 10, 2026 makes public OI eight hours old across futures/options;
qualifying Block RFQ trades may publish late with their original execution clocks.
Use publication/receipt ordering, not execution time alone, in a causal join. This
change must not be backdated to 2025. November 24 also coalesces raw updates, and
November 27 changes ticker cadence and temporarily disables public settlement
methods. The current API is not a static substitute for a versioned archive.

## US options: check the institutional route first

[WRDS's OptionMetrics description](https://wrds-www.wharton.upenn.edu/pages/about/data-vendors/optionmetrics/)
lists historical US option bid/ask, IV, sensitivities, volume, OI and corporate-action
information. [OptionMetrics' own product description](https://optionmetrics.com/data-products/)
identifies IvyDB US as end-of-day history including ETFs, with daily updates and
correction patches. SPY/QQQ/NVDA are proposed instruments, not verified extracts.

[WRDS access rules](https://support.wharton.upenn.edu/help/115002504226-how-can-i-log-into-wharton-research-data-services-wrds-)
distinguish eligible institutional account types and dataset-specific approvals.
A university affiliation or WRDS login does not prove an OptionMetrics subscription
or permission for this project's exports. Ask the institution first; do not purchase
an individual substitute before checking existing access. No account was opened or
used here.

A future daily lagged-risk study must preserve US trading sessions/holidays,
corporate actions, OI as-of semantics, actual availability and later revisions. It
must not treat Friday observations as newly observed weekend prices, infer real-time
OPRA access, or train and trade on a same-day file before its actual publication.
Dollar/underlying units and American versus European conventions remain explicit.

## Settlement and Reservoir remain blocked for exact causal use

[SF2's preserved clarification](FREE_SETTLEMENT_CLARIFICATION.md) identifies the
absent June 24, 2026 04:00 UTC funding records for XAUUSDT, XAGUSDT, CLUSDT and BZUSDT;
9,039 TradFi events lack exact references and verified Regular/Special classification.
The current dividend FAQ and clearing Procedure 73A disagree in signs/denominators
and schedules. ER performs no refresh and does not choose a formula by returns.
Only a dated authoritative reconciliation plus event-specific references/types,
conversion rules and lawful reuse can resolve these gaps.

The [Reservoir dataset card](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir)
labels its free subset CC BY 4.0 and describes next-day publication around 10–12 UTC,
daily snapshots shortly after midnight, and minute top-20 books rather than an
order-by-order stream. Its full S3 archive is requester pays. Those facts do not
supply original per-object availability or make regenerated snapshots contemporaneous.
The [prior recorded guide audit](RESERVOIR_ACQUISITION_PLAN.md) identified October 15,
2026 regeneration; the linked provider guide was inaccessible during ER. Preserve
that dated evidence rather than silently treating the current subset as the original
historical version. No wallet rows or new provider objects were accessed here.

## Unsent clarification drafts

These are reviewable drafts only; nothing was sent.

**Tardis / historical execution and chain metadata:**
“Please identify the documentary coverage and compressed sizes for Binance USDS-M
BTCUSDT/ETHUSDT/SOLUSDT quotes or native bookTicker on January 1, 2025, and Deribit
OPTIONS chain on that same date. Which incident logs, timestamp fallbacks and exact
historical instrument/Greek/OI conventions apply? Does the supplied metadata actually
cover every effective lot/notional/tick change, or only best-effort observations?
Please distinguish indicative fees from account-specific fees. Can an academic
research project retain samples, publish non-reconstructive numerical reports and
code, and share any learned coefficients? We request clarification only, no purchase.”

**Institution/library / WRDS OptionMetrics:**
“Does my eligible institutional account include IvyDB US for SPY, QQQ and NVDA,
including historical bid/ask, IV/Greeks, OI, reference and corporate-action fields?
What export, retention, collaboration, model-sharing and publication restrictions
apply to this project? Please identify the delivery/correction timestamps and OI
as-of definitions. I am checking existing entitlement, not authorizing a new license.”

**Official Deribit / historical option dictionary:**
“Is there a lawful public historical full-chain archive for January 1, 2025 with
instrument versions, contract size, premium/Greek units, expiry timestamp, underlying
reference and OI as-of/publication? Please distinguish inverse BTC/ETH and linear
products and identify any later corrections. Does the November 10, 2026 OI/publication
change alter archived fields or only subsequent messages? Current ticker or DVOL
history alone would not meet this request.”

**Binance / exact TradFi settlement:**
“Please explain the absent June 24, 2026 04:00 UTC funding records for XAUUSDT,
XAGUSDT, CLUSDT and BZUSDT, and provide the lawful historical route to actual event
IDs, effective time, mark reference and Regular/Special type. Which dated rule and
notice resolves the dividend FAQ versus Procedure 73A formula and schedule
inconsistencies documented in SF2? Please confirm positive-rate cashflow convention,
settlement tolerance, ETF adjustments, contract conversion and vendor-derived mark
reuse rights. We request clarification, not account access or orders.”

**Hydromancer / Reservoir lineage:**
“For the already inspected design-period position snapshots through June 2026,
please identify original block/event times, object versions/hashes, first publication
and later regeneration times, including the October 15, 2026 account-mode revision.
Can original versions still be obtained, and is a small free metadata manifest
available? Please distinguish continuous mark/OI history from liquidation-trigger
marks and specify matched snapshot/label coverage and permitted aggregate research
publication. Do not initiate any paid/requester-pays delivery.”
