# MR1 implemented trainable CPU architecture

The additive `trading_agents/v2/moe_research/` module implements a trainable XV V3
shared predictor, three independent residual expert objects, a learned linear
softmax router, matched B4/B5 controls, and separate coefficient/Adam state for
each parameter block. Full-batch analytic QLIKE gradients include the softmax gate,
bounded residual links, final variance bounds and ridge penalty. Training evaluates
all heads and reports that cost; it does not claim sparse training.

The soft path combines all eligible heads. The top-1 path chooses a head before
calling its feature provider or prediction function; inactive specialists are not
computed. Ties use the lowest eligible index. Invalid/missing context or all missing
heads fall back to the shared estimate; an unavailable shared estimate abstains.
Requested, feature and actual head calls are separate, including invalid attempts.

`SpecialistContract` and `DomainObservation` describe price, funding/positioning,
microstructure, liquidation, options and cross-market extensions. Inputs carry
availability/source metadata, and incompatible targets/units are rejected. Only
price-derived variance specialists are instantiated in this experiment. Unavailable
domains are never zero-filled into a claimed real-data expert.

`MatureFeedback` retains the model version and executed forecasts, rejects early
or conflicting outcomes, and exposes only mature training records. Sparse inactive
head losses remain unobserved. It supports later continual-learning policies without
silently updating this frozen study or inventing counterfactual feedback.

```mermaid
flowchart LR
 P[Eligible native price history] --> S[Always-on trainable shared V3]
 P --> C[Cheap causal context]
 C --> G[Learned softmax router]
 G --> D[Soft: all eligible heads]
 G --> K[Top-1: select before feature/model calls]
 D --> H[Three independent trainable residual experts]
 K --> H
 S --> V[Positive variance forecast]
 H --> V
 V --> T[Existing typed risk ForecastPacket]
 T --> R[Existing multi-asset portfolio and independent risk]
 R --> E[Existing offline OMS and ledger]
 V --> M[Wait for mature observed outcome]
 M --> F[Observed-only feedback and future training records]
 X[Optional domains: extensible, unavailable inputs disabled] -.-> H
```

The opt-in adapter extends the existing capability registry; it does not modify
the default registry or introduce a new allocator/ledger. The integration fixture
uses actual newly fitted forecasts with explicitly synthetic fixed directions,
simulated fills, existing independent cashbook checks, checkpoint restoration and
mature outcomes. This validates integration, not market PnL or a directional signal.

Eleven new tests check every handwritten gradient coordinate against finite
differences; independent optimizer states; exact resume; selected-head call spies;
fallbacks, extreme scores and positive bounds; train-only scaling; maturity and
OOF timing; observed-only/idempotent feedback; domain units; and integrated risk,
fills, accounting and outcomes. The complete suite passes 331 tests locally.
An initial extreme-bound test exposed floating rounding in exp(log(10)); the new
prediction path explicitly enforces the declared bound after exponentiation.
No historical or synthetic study outcome was used to choose that correction.

This stage establishes capability. MR2/MR3 provide the empirical assessment; no
model is promoted and no optional dataset is required to start those experiments.
