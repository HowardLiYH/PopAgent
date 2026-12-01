# Reservoir acquisition plan: B−1, no paid action authorized

**Recommendation: spend $0 now.** Resolve historical version/availability and mark-label
provenance before buying a larger archive. Free cached data already establish the
schema limitation. A small optional paid metadata/sample plan is specified below,
but it is neither approved nor executed. No AWS account/profile/credential was read.

## Verified sources and boundaries

The [provider dataset card](https://huggingface.co/datasets/Hydromancer/hyperliquid-reservoir)
identifies CC BY 4.0, a dated free subset, sparse position snapshots and a daily
requester-pays archive in Tokyo (`ap-northeast-1`). It describes next-day publication
around 10:00–12:00 UTC, not guaranteed per-object receipt. The direct Reservoir docs
redirect was inaccessible through the web tool; the official linked
[query guide](https://hydromancer.xyz/blog/exploring-reservoir) was accessible.

The guide says snapshots were regenerated on October 15, 2026 for account-mode
handling, and S3 snapshot filenames carry block number and event timestamp. Neither
fact establishes original accessibility of the current version. Capture time and
historical publication must be distinguished. No S3 key was listed or fetched to
verify the advertised filenames. The card's monthly filenames discard that detail.

[Public metadata](https://huggingface.co/api/datasets/Hydromancer/hyperliquid-reservoir)
currently matches the cached revision `6b40203b4363771c26d4b1ecfda7dca92263e3d4`.
Repository creation is 2026-10-21; last modification is 2026-11-19. These are repository
metadata, not original S3 release times or complete version history. File/receipt
hashes are in [evidence](../../artifacts/v2/liquidation-feasibility-20261201/public_source_receipts.json).

The [official Hyperliquid archive description](https://hyperliquid.gitbook.io/hyperliquid-docs/historical-data)
advertises asset contexts and L2 archives, with approximately monthly uploads and
possible missing data; its historical buckets are also requester pays. It does not
certify minute mark coverage or guarantee timely availability. Do not substitute
trade candles for marks, event-triggered liquidation marks for a complete mark path,
or current API observations for historical marks.

## Existing free inventory, checked first

The prior [Stage 3 audit](../../pilots/free/results/STAGE3_LIQUIDATION.md) already
holds 15 pinned files, 201,689,265 bytes: 13 monthly/sparse position dates, December
2025 and November 2026 liquidation fills. It inspected all those periods previously.
This package rehashed **only seven design-period snapshots through June 2026 and
the December 2025 label file**, 81,086,245 local bytes, and read their Parquet footers.
All eight match published hashes. No new row-level outcomes or market files loaded.
Position schemas still lack an exact capture/block timestamp and have no embedded
metadata keys. See [local receipt](../../artifacts/v2/liquidation-feasibility-20261201/local_design_metadata.json).

Free material is enough for parser/schema and aggregate-map prototypes. It is not a
consecutive daily panel. Earlier published BTC/ETH threshold coverage and fill checks
can be reused as descriptive engineering evidence; they do not establish temporal
validity, correct historical OI, or predictive effect. Wallet rows remain local.

The proposed design boundary is no later than 2026-06-30. July–November 2026 is **not
an untouched reserve**: prior Stage 3 inspected its snapshots and November labels,
and prior work inspected overlapping prices. A new independent confirmation would
need an explicitly approved fresh reservation, separate from the disabled V2
January–March 2027 window. No held-out outcomes are opened here.

## Provider-documented prefixes; object existence unverified

All Reservoir paths below are relative to `s3://hydromancer-reservoir/`, region
`ap-northeast-1`, as documented in the provider guide/card. These are planning paths,
not a successful inventory. Require exact-object/version confirmation after approval.

| Needed input | Documented prefix/pattern | Feasibility role |
|---|---|---|
| Native perp positions | `by_dex/hyperliquid/snapshots/perp/date=YYYY-MM-DD/{block}_{timestamp}.parquet` | Exact snapshot state/version; free monthly copies first |
| All-venue positions | `global/snapshots/perp/all/date=YYYY-MM-DD/` | Broader fallback only if necessary; avoid mixing venues |
| Forced-close fills | `by_dex/hyperliquid/fills/perp/liquidations/date=YYYY-MM-DD/fills.parquet` | Both market and backstop semantics; do not blindly retain takers only |
| Optional account values | `global/snapshots/account_values/date=YYYY-MM-DD/` | Cross-margin study only if separately justified; not default |
| Optional book | `by_dex/hyperliquid/orderbook/1m/perps/date=YYYY-MM-DD/BTC.parquet` | Future feature/execution context, not liquidation marks |
| Candidate mark/OI source | `s3://hyperliquid-archive/asset_ctxs/[date].csv.lz4` | Different bucket; region, schema, frequency, coverage and price unverified; excluded from proposed Reservoir request |

Fills contain fragments of forced closure; group with venue/market, liquidated-account
identity and verified event identifiers, retaining partial fills and separating ADL.
Native BTC/ETH are not HIP-3 symbols. This document proposes no label aggregation
rule as already validated. Required mark/OI source remains an explicit blocker.

## Cost verification and conservative estimate

Public AWS offers checked December 1 UTC:
[Tokyo S3](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonS3/current/ap-northeast-1/index.json),
version `20261129213300`, and
[Tokyo Data Transfer](https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AWSDataTransfer/current/ap-northeast-1/index.json),
version `20261119105841`. Selected SKUs/price dimensions are
[recorded](../../artifacts/v2/liquidation-feasibility-20261201/verified_price_dimensions.json).
The S3 offer's zero-priced transfer line alone is insufficient: the separate
AWSDataTransfer offer lists ordinary internet egress at $0.114/GB in the first tier.

| Component | Published USD rate used for planning |
|---|---:|
| LIST / tier-1 requests | $0.0047 per 1,000 |
| GET / other tier-2 requests | $0.00037 per 1,000 |
| Tokyo internet egress, first charged tier | $0.114 per billing GB |

For a conservative upper estimate use decimal bytes/1e9 times $0.114 (no free credit
assumed), plus request charges; this does not undercount a binary-GB convention.
Provider average sizes suggest three 29 MB position files plus three 1 MB liquidation
files would be about 90 MB before reuse. Size, storage class, compression, retries,
range requests, object version and actual account pricing remain unverified.
Unknown retrieval fees or a different storage class stop the request, rather than
being silently treated as zero. Do not add account values, all fills, compute servers,
transfer acceleration, replication or another bucket.

Illustrative cap: **1,000,000,000 transferred bytes, 200 LIST plus 800 HEAD/GET calls
including retries**, charged-tier estimate at most about $0.11524 before tax under
those rates. Proposed total budget **$1**, with an operational estimate cutoff $0.50
and byte/request stops, leaves contingency; it is not a guarantee of final billing.
For contrast, 40 decimal GB alone would be about $4.56 before requests/tax and cannot
fit safely alongside working/expanded files on the observed 32.2 GB free disk.
The earlier $5/40 GB suggestion is not approved and is not recommended here.

[Requester Pays documentation](https://docs.aws.amazon.com/AmazonS3/latest/userguide/RequesterPaysBuckets.html)
requires authenticated request billing; this is paid access even if credits might
later offset a charge. AWS's [shared free-transfer allowance](https://aws.amazon.com/ec2/pricing/on-demand/)
does not establish this account's remaining allowance or request charges.
[AWS Budgets](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html)
can lag consumption/billing; an alert is not an immediate hard cap. No billing account
was inspected and no settled-charge claim is made.

## Conditional next request; do not execute these steps now

First obtain a public version/availability explanation and mark-source metadata.
If those make a specific feasibility question answerable, ask for **all three**:
$1 maximum authorized spend, 1 GB maximum transfer (and request limits above), and
an existing locally configured least-privilege read-only AWS CLI profile name.
The user configures it locally; never send keys/passwords or alter account permissions.
Any separate Hyperliquid historical bucket needs its own region/price/scope check.

Proposed sample dates, selected from existing design snapshots without outcome ranking:
2025-12-15, 2026-03-01, 2026-06-01. Reuse free bytes if the exact source/version mapping
is defensible. First inspect metadata only; stop before downloading a sample when
version or timing is unidentifiable. No full daily acquisition, test opening or new
collector follows automatically from sample approval.

Dry-run representation only (the program prints argument lists; it never runs AWS):

```python
profile = "USER_APPROVED_READ_ONLY_PROFILE"  # placeholder, not credentials
commands = [["aws", "s3api", "list-objects-v2", "--bucket", "hydromancer-reservoir",
             "--prefix", "by_dex/hyperliquid/snapshots/perp/date=2025-12-15/",
             "--max-keys", "100", "--no-paginate", "--region", "ap-northeast-1",
             "--request-payer", "requester", "--profile", profile]]
for argv in commands:
    print(argv)  # STOP: no subprocess, network, shell or credentials
```

LIST has no safe “free dry-run” API; printing the plan is the dry run. After approved
inventory, exact keys/version IDs would replace placeholders for bounded HEAD/GET;
never execute wildcards or recursive copies. Record bytes including retries/ranges,
request IDs, first observed receipt UTC, ETag, VersionId, LastModified, SHA-256 and
estimated cumulative cost. ETag need not be SHA-256; LastModified need not be first
publication. One in-flight request, at most one retry within the shared caps. Reserve
at least 5 GB free disk, allow <=1 GB compressed and <=4 GB expanded local material;
stop before violating those or projected price caps. No raw wallet publication.

Draft provider questions (not sent): What original snapshot versions/publication
receipts exist? Does the October regeneration use only state available at each block?
Can monthly copies be mapped to exact original block/time and revision? Where are
complete historical mark/OI series, with frequency and availability? How are absent
partitions and backstop/ADL sides distinguished? Can a small free design-only metadata
sample answer these questions?

B−1 stops with [dataset-specific feasibility](L_LIQUIDATION_FEASIBILITY_FULL.md).
No requester-pays LIST/HEAD/GET, AWS setup, contacts, new collector, held-out study or
billing operation was performed. Five bounded direct public documentation/metadata
GETs transferred 2,728,299 bytes; web-tool transfer size is not exposed. New market
file transfer is zero. There is no charge-producing operation in this package.
