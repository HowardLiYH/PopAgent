import numpy as np
from trading_agents.v2.experts import FittedExpert, REGISTRY
from trading_agents.v2.integration import ExpertProvider
from trading_agents.v2.learning import OnlineAggregator
from trading_agents.v2.provenance import digest
from trading_agents.v2.replay import replay
from test_foundation import context
from test_ledger_execution import META, trade


def fixture():
    rng = np.random.default_rng(19)
    x = rng.normal(size=(200, 7))
    y = 0.01 * x[:, 0] - 0.005 * x[:, 5]
    models = tuple(FittedExpert(s).fit(x, y) for s in REGISTRY)
    rows = {}
    events = []
    for i in range(25):
        time = 1 + i * 3600000
        rows[time] = rng.normal(size=7)
        events.extend(
            (
                context("m" + str(i), time, str(100 + i)),
                trade(time + 2, name="t" + str(i)),
            )
        )
    return models, rows, tuple(events)


def test_four_experts_through_risk_fills_ledger_and_mature_feedback():
    models, rows, events = fixture()

    def run():
        return replay(
            events,
            META,
            expert_provider=ExpertProvider(models, rows),
            gate=OnlineAggregator(4, "fixed_share"),
        )

    result = run()
    assert len(result["expert_forecasts"]) == 100
    assert len(result["expert_evidence"]) == 84
    assert result["fills"] and result["orders"] and result["outcomes"]
    assert all(r.approved for r in result["risk"])
    assert len({e.evidence_id for e in result["expert_evidence"]}) == 84
    assert digest(result) == digest(run())
    assert all(abs(sum(r["weights"]) - 1) < 1e-12 for r in result["gate_log"])


def test_optional_domain_and_all_failure_safe_fallback():
    models, rows, events = fixture()
    for disabled in (
        ("perp_ridge", "funding_buckets"),
        tuple(s.expert_id for s in REGISTRY),
    ):
        result = replay(
            events,
            META,
            expert_provider=ExpertProvider(models, rows, disabled=disabled),
            gate=OnlineAggregator(4, "fixed_share"),
        )
        if len(disabled) == 4:
            assert not result["fills"] and result["bridge"]["final_equity"] == 10000
        else:
            assert all(r["weights"][2:] == [0, 0] for r in result["gate_log"])
    # Missing features do not cause model extrapolation or invented funding.
    result = replay(
        events,
        META,
        expert_provider=ExpertProvider(models, {}),
        gate=OnlineAggregator(4),
    )
    assert not result["expert_forecasts"] and not result["fills"]


def test_within_global_factorization_matches_effective_flat_weights():
    from trading_agents.v2.learning import factor_weights

    weights = np.array([0.1, 0.2, 0.3, 0.4])
    domains = ("price", "price", "perp", "perp")
    factors = factor_weights(weights, domains)
    recovered = np.zeros(4)
    for item in factors.values():
        recovered[item["indices"]] = item["mass"] * np.array(item["local_weights"])
    assert np.allclose(recovered, weights, rtol=0, atol=1e-15)
