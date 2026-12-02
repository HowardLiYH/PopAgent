# Modular Financial Risk and Control — interview brief

**Problem.** Does learned specialization improve financial risk decisions beyond strong conventional variance predictors? Sharing, specialization, action quality and trading outcomes are separate questions.

**Method.** PopAgent implements an always-on pooled HAR predictor, three independent bounded log-variance heads and a learned softmax router, with separate optimizer states, genuine top-1 inference and mature feedback. Direct-context B4 is the near-capacity control (43 versus 42 correction parameters); uniform heads B5 is smaller. Monthly causal out-of-fold training avoids in-sample residual leakage. The final study restores frozen forecasts rather than refitting.

**Evidence.** Earlier 48 synthetic cases demonstrate useful learning on separable regimes, but top-1 loses accuracy and recurrence exposes harm. The 2026 cross-asset router increment is inconclusive and weaker than pooled/uniform controls. The final 2025 BTC/ETH/SOL study has 364 paired joint dates. Fixed-basket excess risk-target loss MR-S minus B4 is **−0.000668**,95%interval **[−0.003251,+0.001852]**; pooled HAR is descriptively better. All 12 cost-bearing long-only account paths lose money; base MR-S ends 9803.37 USDT versus 9820.33 B4 from 10000. All 13 journals reproduce byte-for-byte from source inputs without fitting.

**Contribution.** A working, reproducible empirical comparison connecting prediction, covariance, constrained actions and account outcomes. No first-MoE, new-controller or alpha claim. The scalar minimizer is elementary; the hindsight proxy loss is not true-variance proper scoring, return regret or dynamic optimal control. No forecast-scale cap actually binds in this sample.

**Limits.** Reused dates, selected contracts, modeled availability, incomplete historical rules, assumed hourly-open depth and no intrahour liquidation. OI remains blocked; FI was not started. Periodic refits do not establish continual retention.

**Research direction.** Learning Allocation is separate foundational modular-learning research; PopAgent tests empirical financial risk decisions; InformationEfficientControl is the principal forward physical-control/world-model direction. The connecting question is which learned distinctions improve actual decisions. No physical theorem or proposed allocator is imported into finance, and this completed package authorizes no further experiment.

**Candidate preparation.** Be ready to derive HAR inputs, the softmax residual gradient, causal OOF logic, QLIKE, PSD covariance, bounded scale minimization and the distinction between marks/fills/funding. Explain date dependence and why a small point gain is inconclusive. The owner should specify personal contributions and AI assistance accurately; this brief does not assert mastery or sole authorship.
