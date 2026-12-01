"""Frozen rule-scenario admission on order deltas, never on subsequent fill fragments."""

from copy import deepcopy
from decimal import Decimal, ROUND_FLOOR

from ..cross_asset.xpr.account import number
from ..execution_fidelity.engine import MarkEngine, MODE
from ..execution_fidelity.marks import HOUR, DELAY
from ..provenance import digest

D = Decimal
CLASSES = {"SUPPORTED_DATED_SCENARIO", "CURRENT_METADATA_COUNTERFACTUAL"}
VERSIONS = {"RA1-current-2026-12-01", "dated-notice-with-EF-research-assumptions-v1"}


def resolve_rule(registry, symbol, when):
    rule = deepcopy(registry.get(symbol))
    if (
        not rule
        or rule.get("evidence_class") not in CLASSES
        or rule.get("version") not in VERSIONS
    ):
        return None
    if when < rule["effective_from_ms"] or (
        rule["effective_to_ms"] is not None and when >= rule["effective_to_ms"]
    ):
        return None
    if rule.get("sol_change_ms") is not None and when >= rule["sol_change_ms"]:
        rule["minimum_quantity"] = rule["sol_minimum_after"]
        rule["version"] += ":scheduled-after"
    for key in ("step", "minimum_quantity", "minimum_notional"):
        if rule.get(key) is None:
            return None
        number(rule[key], True)
    if rule["maximum_quantity"] is not None:
        if number(rule["maximum_quantity"], True) < number(rule["minimum_quantity"]):
            raise ValueError("maximum below minimum")
    return rule


def round_delta(delta, minimum, step):
    """Largest magnitude <= abs(delta) on minQty + n*step; never round risk up."""
    delta, minimum, step = number(delta), number(minimum, True), number(step, True)
    magnitude = abs(delta)
    if magnitude < minimum:
        return D(0)
    rounded = (
        minimum
        + ((magnitude - minimum) / step).to_integral_value(rounding=ROUND_FLOOR) * step
    )
    return rounded.copy_sign(delta)


def adapt(account, registry, when, weights):
    targets, audit = {}, []
    for symbol, weight in sorted(weights.items()):
        if symbol not in account.positions:
            raise ValueError("unknown weight symbol")
        weight = number(weight)
        held = account.positions[symbol]["q"]
        row = dict(
            symbol=symbol,
            held_quantity=str(held),
            desired_quantity=None,
            raw_delta=None,
            rounded_delta=None,
            admitted_delta="0",
            mark=None,
            mark_boundary_ms=account.price_clocks.get(symbol),
            evidence_class="UNKNOWN",
            rule_version=None,
            reasons=[],
        )
        targets[symbol] = str(held)
        rule = resolve_rule(registry, symbol, when)
        if rule is None:
            row["reasons"] = ["unknown_or_out_of_interval_rule"]
        elif symbol not in account.prices or not (
            account.price_clocks[symbol] + DELAY < when
            and when - account.price_clocks[symbol] <= 2 * HOUR
        ):
            row["reasons"] = ["missing_stale_or_unavailable_mark"]
        else:
            price = account.prices[symbol]
            desired = account.equity * weight / price
            raw = desired - held
            rounded = round_delta(raw, rule["minimum_quantity"], rule["step"])
            row.update(
                desired_quantity=str(desired),
                raw_delta=str(raw),
                rounded_delta=str(rounded),
                mark=str(price),
                evidence_class=rule["evidence_class"],
                rule_version=rule["version"],
                assumed_fields=rule.get("assumed_fields", []),
                rule=rule,
                was_rounded=raw != rounded,
            )
            if not raw:
                row["reasons"] = ["zero_delta"]
            elif not rounded:
                row["reasons"] = ["below_minimum_quantity"]
            elif rule["maximum_quantity"] is not None and abs(rounded) > D(
                rule["maximum_quantity"]
            ):
                row["reasons"] = ["above_maximum_quantity"]
            elif abs(rounded) * price < D(rule["minimum_notional"]):
                row["reasons"] = ["below_minimum_notional"]
            else:
                targets[symbol] = str(held + rounded)
                row["admitted_delta"] = str(rounded)
        audit.append(row)
    return targets, audit


class RuleEngine(MarkEngine):
    def __init__(
        self,
        symbols,
        mode=MODE,
        initial="10000",
        cost_multiplier=1,
        *,
        registry,
        scenario,
    ):
        super().__init__(symbols, mode, initial, cost_multiplier)
        self.registry = deepcopy(registry)
        self.scenario = scenario

    def propose_weights(self, identity, t, weights):
        weights = {s: str(number(str(w))) for s, w in weights.items()}
        targets, audit = adapt(self.account, self.registry, t, weights)
        return self.act(
            dict(
                id=identity,
                kind="proposal",
                known_ms=t,
                targets=targets,
                snapshot=digest(self.account.state()),
                weights=weights,
                scenario=self.scenario,
                rule_registry_hash=digest(self.registry),
                adapter=audit,
                reduce_only=False,
            )
        )

    def act(self, command):
        if (
            command.get("id") not in self.action_ids
            and command.get("kind") == "proposal"
        ):
            if command.get("reduce_only") is not False:
                raise ValueError(
                    "unregistered explicit reduce-only intent; no exemption"
                )
            targets, audit = adapt(
                self.account, self.registry, command["known_ms"], command["weights"]
            )
            if (
                command.get("scenario") != self.scenario
                or command.get("rule_registry_hash") != digest(self.registry)
                or command.get("targets") != targets
                or command.get("adapter") != audit
            ):
                raise ValueError("altered rule adapter or registry")
        return super().act(command)

    def checkpoint(self):
        return dict(
            super().checkpoint(),
            registry=deepcopy(self.registry),
            scenario=self.scenario,
        )

    @classmethod
    def restore(cls, checkpoint):
        engine = cls(
            checkpoint["symbols"],
            checkpoint["mode"],
            checkpoint["initial"],
            checkpoint["cost_multiplier"],
            registry=checkpoint["registry"],
            scenario=checkpoint["scenario"],
        )
        for row in checkpoint["actions"]:
            engine.act(row["command"])
            if engine.actions[-1] != row:
                raise ValueError("tampered rule journal")
        engine.account.halted = checkpoint["account"]["state"]["halted"]
        if engine.checkpoint() != checkpoint:
            raise ValueError("rule checkpoint mismatch")
        return engine
