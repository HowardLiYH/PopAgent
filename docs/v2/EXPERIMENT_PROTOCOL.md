# V2 initial experiment protocol

Version 2026-11-30 / foundation-1. The master roadmap is a specification; this is the
initial runnable protocol boundary, not a claim that all scientific studies are frozen.

* Engineering: local immutable BTC fixtures, no trade and a precommitted price-only
  rule, exact Decimal reconciliation; no profitability threshold. Same manifest must
  produce identical decisions/fills/equity on two runs. No exchange access.
* Primary real forecast task: four-hour simple mark return, squared error against zero,
  full-feature Ridge, best training-selected fixed expert and equal/Hedge/fixed-share.
  MAE/direction are secondary. Financial endpoints are separate and require G1.
* Hyperparameters, loss clipping/scaling and chronological splits must be explicit
  in a validated config before evaluation. Purge overlapping labels at boundaries;
  train and gate updates use only matured outcomes. Score matched eligible forecasts;
  report full missingness/coverage separately. No post-inspection threshold changes.
* Uncertainty: paired blocks for dependent market observations; paired independent
  seeds for synthetic scenarios. Costs/latency and shared risk rules stay identical
  across model comparisons. No independent-sample intervals for overlapping labels.
* Confirmatory studies need a new sealed protocol, untouched eligible observations,
  declared effect threshold, sample/event counts and stopping rule. No eligible
  four-hour historical mark/oracle series is currently demonstrated in the local cache.
* Synthetic experiments will freeze generator families, seeds, delay, context/missing
  controls, metrics and acceptance checks in `M3_SYNTHETIC_PROTOCOL.md` before runs.
  Synthetic mechanism evidence never establishes market alpha.

Commands (from the V2 branch, Python 3.11+):

```sh
python -m pip install -r configs/v2/requirements.txt
python tools/v2/check.py
python -m trading_agents.v2 validate-config path/to/config.json
python -m trading_agents.v2 verify-manifest path/to/manifest.json --root path/to/run
```

Replay/shadow have no network/order transport. Binance is paused. The health-check
schedule was deleted; this work does not schedule jobs or change the collector.

## Reconciled research rules for new studies

Adopted with the [bounded package](WORK_PACKAGE_20261201.md), December 1 UTC /
November 30 New York. The foundation section above is a dated initial record; its
then-paused Binance state is superseded by separately authorized operations.
These prospective governance rules do not amend any frozen study or retroactively
change old uncertainty statements, parameters, sample counts or decisions.

1. **Declare a decision.** State the action changed by positive, negative and
   inconclusive evidence, primary target/metric/comparator, information and search
   budgets, endpoint, stopping rule and any scientifically necessary co-primary tests.
2. **Establish informativeness before primary access.** Choose the smallest effect
   of practical/scientific interest (SESOI), direction, significance allocation and
   target power (default 80% when meaningful). Estimate paired-loss variability and
   dependence using named design dates or development seeds only. Report sample
   units, effective-count assumptions and rare-event counts. For serial/cross-asset
   evidence use date-block/cluster simulation preserving relevant dependence.
3. **State the approximation.** For a normally distributed estimated paired effect
   with standard error SE, a two-sided superiority screen has approximate minimum
   detectable effect `(z_(1−alpha/2) + z_(0.8)) × SE`. A one-sided test uses
   `z_(1−alpha)` instead. Adjust alpha for the prespecified family when appropriate.
   This is a design approximation assuming adequate normality, a reliable SE and
   the declared alternative, not a universal small-sample guarantee. Nonzero margins
   require power at an alternative beyond that margin; a test cannot have 80% power
   exactly at its null boundary. Use simulation or prespecified precision planning
   for noninferiority, ratios, rare events or small cluster counts. Report uncertainty
   in the planning estimate. Prior effects may be selected or inflated; they are
   context, never the sole denominator or sample-size justification.
4. **Stop an uninformative design.** If detectable effects are too large for the
   SESOI, defer, obtain approved adequate data, narrow the question without primary
   outcomes or label an engineering/design pilot. Freeze any revised count before
   execution; no expansion after seeing primary outcomes.
5. **Handle multiplicity for the actual decision.** A family of superiority claims
   uses Holm or another justified prespecified familywise procedure with raw and
   adjusted results and compatible confidence statements. A conjunctive decision
   requiring every superiority/noninferiority component uses appropriate
   intersection-union logic: rejection of every component null controls the global
   union null at the component level, without asserting simultaneous interval
   coverage. Separate multiple selectable winners/claims may still require correction.
   Label secondary analyses exploratory; do not apply Holm mechanically to every
   descriptive column or promote a post-hoc winner.
6. **Require relevant information before utility efficacy.** Credible design-window
   evidence must concern the proper endpoint: return prediction, tail risk, volatility,
   calibration, execution cost or another declared objective. Lower return MSE is not
   required for a risk hypothesis. Financial utility then needs its own matched
   risk/cost protocol. Accounting, no-trade, stress and engineering fixtures are exempt
   from the efficacy screen, but cannot establish profitability.
7. **Protect samples.** Separate development, tuning, untouched confirmation and
   prospective evidence. Freeze features/targets, sample/exclusions, models, code,
   costs, power, multiplicity and decision thresholds before human authorization to
   open locked financial outcomes. Prior price inspection is not automatically
   evaluation of a new feature, but reused outcomes can still influence design;
   disclose contamination and require fresh prospective confirmation for strong claims.
8. **Preserve failures and hard gates.** Archive every comparison. Close the tested
   candidate rather than declaring a whole scientific question impossible. No
   retuning, seed/period selection, threshold relaxation or reopening without a new
   justified and authorized hypothesis. Any failure of chronology, accounting,
   independent risk, eligibility, reproducibility or access blocks promotion.

The 2027 V2 [reservation](../../configs/v2/experiments/confirmation_reservation.json)
remains disabled. Publication/receipt time is distinct from economic event time.
Full-information missing-loss proxies cannot be relabeled genuine feedback for
unexecuted sparse experts. Exact statistical/design choices belong in each new
preregistered protocol, not implicit defaults chosen after outcomes.
