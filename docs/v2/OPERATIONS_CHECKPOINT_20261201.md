# Operations checkpoint: Package D, report/design only

Both live-worktree source locks were checked directly against their file bytes
(13 Binance and 7 Hyperliquid files); [verification](../../artifacts/v2/operations-status-20261201/source_locks.json).

No schedule, permission, source lock, collector, frozen calendar or operational
state was changed for this package. No new Binance/Hyperliquid API request was made.
Read-only evidence was captured at **2026-12-01T04:19:26.225232+00:00**; [receipt](../../artifacts/v2/operations-status-20261201/status_receipt.json).

## Binance frozen paper experiment

The last verified local and published checkpoint remains **2026-12-01T03:03:08.917050+00:00**
(November 30, 22:03 New York). It records a successful observation refresh,
4,611 observations, 231 audit events,
5 missed decisions and **zero prediction batches or simulated
fills**. This is not continuous-health evidence. The subsequent 04:00 UTC slot is
not described by that checkpoint; no current decision count is inferred or backfilled.

The automation is configured **ACTIVE**, hourly at minute 1,
with failed-run notifications. App automation view succeeded and its local
configuration was read. Configuration does not prove each trigger executed.
The fixed four-hour decision calendar runs November 30, 2026 08:00 UTC through
May 29, 2027 08:00 UTC, with the original five-minute grace window. A local computer
and app must be available; missed opportunities remain missing.

Canonical source identity: `05013b32abd7b8954ec57303f464c467c567c9bb059c79f0e9827ebc2689858e`.
Protocol identity: `d9aa70007dceb2c7654519f2ee883c69e0803ad6ed933f56a20defd4db6ea1b9`.
Audit head: `3f420e809b817b97c6abae62f2adae5b0f2c887cba2dd71a18361c0818039538`.
The original setup manifest's HTTP451 state is historical; later successful
observations supersede it as the last verified access result. Existing user
permission remains unchanged; neither a VPN instruction nor new access eligibility
is inferred from this package.

**User decision remains optional:** retain the current schedule, pause it, or close
the frozen experiment. Until separately instructed, retain it. A pause/closure
would need a verified schedule change and appended offline/final checkpoint,
without rewriting journals or the fixed calendar. This report does not perform it.

## Hyperliquid collector

The cancelled health-automation configuration is absent. It has not been recreated.
A local collector heartbeat was 19.4 seconds old
when read, reported `collecting`, 338,923 unique trades added
in that process and 14 reconnects. Its local evidence usage was
193,619,599 bytes against the unchanged **5,000,000,000-byte cap**.
That supports recent heartbeat activity only, not uninterrupted coverage or
reconciliation of every stream message.

The published quality report is still dated November 30 15:39 UTC and had zero
usable flow hours. This package did not recompute matched flow hours and does not
present that stale zero or the newer trade count as current training coverage.
The **5,000 complete matched hourly rows** requirement, settlement evidence gate
and separate activation protocol remain unmet/unverified; the full three-component
model is not activated.

Local free disk was 30,517,972,992 bytes at the receipt. No imminent disk
failure was observed. No retention deletion, model change, scale certification,
new service or GS C1–C4 work was performed.

## Prospective capture sketch: not installed

Package B−1 has not established B0/B5 feasibility. The following is a conditional
receipt-time design only, requiring a separate source/budget/schedule approval.
A possible pilot would check one declared previous-day position/liquidation partition
once daily at 13:00 UTC for seven days, without assuming its arrival. Provider
schedule statements are not guarantees. Stop on missing versions, unknown prices,
unauthorized sources or budget/coverage failures; no unbounded retry/backfill.

Before activation specify exact bucket/service, read-only profile if billed,
maximum total bytes/requests/charge, one retry ceiling, <=1 GB raw and <=4 GB
expanded disk, 5 GB free-space floor, storage lifetime and backup destination.
Record first observed UTC receipt, processing completion, economic block/time,
SHA-256, ETag/VersionId, LastModified, source URL/key, requests/bytes and estimated
cumulative charge in an append-only journal. ETag and LastModified do not replace
content hashes or original publication evidence. Preserve revisions and all failed
checks; archive and test restoration. Publish aggregates/manifests only, no wallets.

Predictions, if separately authorized, would begin after actual receipt and all
other feature availability checks. Delayed daily files cannot provide same-day
snapshot-time forecasts. If an earlier decision is essential, first verify another
lawfully accessible source and its actual timestamps; do not install a collector
or assume an API key/plan from this sketch.

D1–D4 reporting/design is complete; operational changes and capture activation
remain unapproved. No trading claim or new account charge results from this status
check. Final package completion does not cancel the independently authorized pilot.

## User clarification after the report

The user asked what the Binance paper experiment is and stated that the VPN is on
and Binance access should be available. The experiment was explained as the frozen
forward simulation using public observations, with no real orders. No pause/closure
was requested. Retain the active schedule and existing access authorization; a
connectivity assumption is not a verified scheduled prediction or current health
receipt. No new network probe or operational change accompanied this clarification.

The user subsequently explicitly requested proceeding with the paper experiment
and verifying access. That later operational invocation is recorded separately in
[paper readiness](BINANCE_PAPER_READINESS_20261201.md); it does not change the dated
D receipt or its no-probe scope. The active schedule and frozen model remain intact.
