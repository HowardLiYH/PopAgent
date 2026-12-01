# Learning literature checkpoint — November 30, 2026

This is a verified prior-art map for the implemented M4 mechanism and the declared
M5 controls. It is not a systematic-review completeness claim, proof of novelty or
evidence of market profitability. A final research-paper search remains necessary.

| Mechanism | Primary reference checked | Consequence for PopAgent |
|---|---|---|
| Switching expert reliability | Herbster & Warmuth, [Tracking the Best Expert](https://mwarmuth.bitbucket.io/pubs/J39.pdf), 1998 | Fixed-share/expert tracking is established. The current delayed/clipped implementation needs its own assumptions; no theorem is inherited automatically. |
| Contextual weighting of experts | Jacobs et al., [Adaptive Mixtures of Local Experts](https://www.cs.toronto.edu/~hinton/absps/jjnh91.pdf), 1991 | Contextual routing and multiple experts are prior art. Two-level factorization alone is algebraically equivalent to flat weights. |
| Parameter retention | Kirkpatrick et al., [Overcoming catastrophic forgetting](https://arxiv.org/abs/1612.00796), 2016 preprint / 2017 PNAS | Forgetting concerns learned parameters changing across tasks. EWC protects important parameters; PopAgent's gate-memory benchmark does not implement or validate EWC. |
| Replay | Rolnick et al., [Experience Replay for Continual Learning](https://arxiv.org/abs/1811.11682), 2018 preprint / NeurIPS 2019 | Keeping past observations is an established retention control. The proposed small Ridge replay is a transparent baseline, not a reproduction of their RL results. |
| Modular retention and transfer | Rusu et al., [Progressive Neural Networks](https://arxiv.org/abs/1606.04671), 2016 | Preserving prior modules while adding transferable connections is established. A checkpoint bank is not a progressive neural network. Extra storage/capacity must be counted. |
| Population-based copying/search | Jaderberg et al., [Population Based Training](https://arxiv.org/abs/1711.09846), 2017 | Population/hyperparameter exploration under a budget is prior art; it does not justify unconditional copying of the currently best financial expert. |
| Diverse archives | Mouret & Clune, [Illuminating search spaces by mapping elites](https://arxiv.org/abs/1504.04909), 2015 | Preserving diverse high-performing solutions is established. Reversible dormancy alone is not MAP-Elites or a novelty claim. |

The frozen M4 structural candidate failed its declared promotion rule. Its slower
domain clock and local shrinkage are now documented negative evidence, not a new
successful architecture. M5 separates contextual competence, compute-limited
archive selection, actual coefficient adaptation and validation-gated transfer.
Any contribution would need reproducible improvement against these conventional
controls under causal data, matched observation/search budgets and measured cost.

GAUSE/NicheMem-inspired allocation or retrieval remains optional and deferred. No
implementation, citation identity, performance guarantee or integration is assumed
from those project names. A separately identified source audit and new fixed-budget
experiment would be required before adopting such components.

## Package C: recurring-expert comparator (verified December 1, 2026 UTC)

Bousquet and Warmuth, [Tracking a Small Set of Experts by Mixing Past Posteriors](https://www.jmlr.org/papers/v3/bousquet02b.html), JMLR 3 (2002), 363–396. Figure 1/Table 1 define loss-updated weights followed by a mixture of posteriors; section 4.3 gives uniform and inverse-age past variants. Appendix D adds parameters used in their experiments: our fixed gamma=1 form is not a reproduction of those tuned experiments. The paper's loss/realizability and feedback assumptions do not automatically cover our delayed, clipped synthetic adaptation or missing-forecast proxy. No regret, novelty, neural-learning or financial claim is imported. MPP is a weighting control; it never chooses expensive experts before inference. [Our precise adaptation and decision](M5_MPP_PROTOCOL.md) preserve the Stage 21 rejection.
