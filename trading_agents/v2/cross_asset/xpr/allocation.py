"""Fixed inverse-volatility policy plus independent N-instrument admission/OMS."""

from copy import deepcopy
from decimal import Decimal, ROUND_DOWN, ROUND_CEILING, ROUND_FLOOR

import numpy as np

from ...provenance import digest
from ..panel import HOUR
from .account import ResearchAccount, number

D = Decimal
ZERO = D("0")


def allocate(signs, variances, sigma):
    signs = np.asarray(signs, float)
    v = np.asarray(variances, float)
    sigma = np.asarray(sigma, float)
    if signs.shape != v.shape or sigma.shape != (len(v), len(v)) or len(v) == 0:
        raise ValueError("allocation shape mismatch")
    if (
        not np.isfinite(signs).all()
        or not np.isfinite(v).all()
        or np.any(v <= 0)
        or not np.isfinite(sigma).all()
        or not np.allclose(sigma, sigma.T)
        or np.linalg.eigvalsh(sigma).min() < -1e-12
        or np.any(np.abs(signs) > 1)
    ):
        return None
    a = signs / np.sqrt(v)
    if not np.any(a):
        return None
    u = a / np.abs(a).sum()
    q = float(np.sqrt(max(0, u @ sigma @ u)))
    if not np.isfinite(q) or q <= 0:
        return None
    tau = 0.10 / np.sqrt(365)
    w = np.clip(min(1, tau / q) * u, -0.25, 0.25)
    # A concentration clip can remove a hedge; enforce forecast ceiling again.
    q2 = float(np.sqrt(max(0, w @ sigma @ w)))
    if q2 > tau:
        w *= tau / q2
    return w


class IndependentAdmission:
    def evaluate(self, account, targets, decision_ms, snapshot, pending, fee, slip):
        reasons = []
        if account.halted or snapshot != digest(account.state()):
            reasons.append("unknown_or_stale_account")
        if set(targets) - set(account.symbols):
            return ["unknown_instrument"]
        if account.last_ms >= decision_ms:
            reasons.append("strict_account_cutoff")
        equity = account.equity
        if equity <= 0:
            reasons.append("nonpositive_equity")
        reserve = ZERO
        for s, p in account.positions.items():
            goal = targets.get(s, p["q"])
            if (p["q"] or goal) and (
                s not in account.prices
                or not account.price_clocks[s] + 300000 < decision_ms
                or decision_ms - account.price_clocks[s] > 2 * HOUR
            ):
                reasons.append("stale_or_missing_price:" + s)
                continue
            if s not in account.prices:
                continue
            price = account.prices[s]
            possibilities = [p["q"], goal]
            possibilities.extend(
                p["q"] + o["remaining"] for o in pending.values() if o["symbol"] == s
            )
            reserve += max(abs(x) for x in possibilities) * price
            if abs(goal) * price > equity * D(".25") + D(".000001"):
                reasons.append("concentration:" + s)
        if reserve * (1 + D(".02") + fee + slip) > equity:
            reasons.append("margin_fee_gap_pending_reserve")
        if pending:
            reasons.append("pending_batch")
        return sorted(set(reasons))


class ResearchEngine:
    def __init__(
        self, symbols, mode="native_trade_proxy", initial="10000", cost_multiplier=1
    ):
        if cost_multiplier not in (1, 2):
            raise ValueError("unregistered cost")
        self.account = ResearchAccount(symbols, mode, initial)
        self.fee = D(".0005") * cost_multiplier
        self.slip = D(".0001") * cost_multiplier
        self.cost_multiplier = cost_multiplier
        self.pending = {}
        self.orders = {}
        self.actions = []
        self.action_ids = {}
        self.risk = IndependentAdmission()
        self.last_ms = -1

    def act(self, command):
        command = deepcopy(command)
        identity = command.get("id")
        fingerprint = digest(command)
        if identity in self.action_ids:
            if self.action_ids[identity] != fingerprint:
                self.account.halted = True
                raise ValueError("conflicting command")
            return False
        if not identity or command["known_ms"] < self.last_ms or self.account.halted:
            self.account.halted = True
            raise ValueError("late/unknown command")
        kind = command["kind"]
        t = command["known_ms"]
        result = {}
        if kind == "proposal":
            targets = {s: number(q) for s, q in command["targets"].items()}
            if any(
                q.quantize(D(".000001"), rounding=ROUND_DOWN) != q
                for q in targets.values()
            ):
                raise ValueError("unrounded target")
            reasons = self.risk.evaluate(
                self.account,
                targets,
                t,
                command["snapshot"],
                self.pending,
                self.fee,
                self.slip,
            )
            result = {"approved": not reasons, "reasons": reasons, "orders": []}
            if not reasons:
                for s, goal in sorted(targets.items()):
                    if goal.quantize(D(".000001"), rounding=ROUND_DOWN) != goal:
                        raise ValueError("unrounded target")
                    delta = goal - self.account.positions[s]["q"]
                    if not delta or abs(delta) * self.account.prices[s] < 1:
                        continue
                    oid = digest((identity, s, str(delta)))
                    order = {
                        "id": oid,
                        "symbol": s,
                        "created_ms": t,
                        "expires_ms": t + 2 * HOUR,
                        "quantity": delta,
                        "remaining": delta,
                        "status": "pending",
                    }
                    self.orders[oid] = order
                    self.pending[oid] = order
                    result["orders"].append(oid)
        elif kind == "print":
            oid = command["order_id"]
            order = self.pending.get(oid)
            if (
                order is None
                or t < order["created_ms"] + HOUR
                or t >= order["expires_ms"]
            ):
                result = {"fill": False, "reason": "missing_early_or_expired_order"}
            else:
                price = number(command["price"], True)
                available = number(command["available_quantity"], True)
                q = min(abs(order["remaining"]), available) * (
                    1 if order["remaining"] > 0 else -1
                )
                q = q.quantize(D(".000001"), rounding=ROUND_DOWN)
                fillprice = (price * (1 + self.slip * (1 if q > 0 else -1))).quantize(
                    D(".00000001"), rounding=ROUND_CEILING if q > 0 else ROUND_FLOOR
                )
                fee = abs(q * fillprice) * self.fee
                projected = {s: p["q"] for s, p in self.account.positions.items()}
                projected[order["symbol"]] += q
                # Worst intermediate pending endpoint at known valuations plus actual current print.
                marks = dict(self.account.prices)
                marks[order["symbol"]] = price
                reserve = sum(
                    (
                        max(
                            abs(projected[s]),
                            abs(
                                projected[s]
                                + sum(
                                    (
                                        o["remaining"] - (q if o["id"] == oid else ZERO)
                                        for o in self.pending.values()
                                        if o["symbol"] == s
                                    ),
                                    ZERO,
                                )
                            ),
                        )
                        * marks[s]
                        for s in projected
                        if projected[s]
                        or any(o["symbol"] == s for o in self.pending.values())
                    ),
                    ZERO,
                )
                hypothetical = self.account.cash + sum(
                    (
                        p["q"] * (marks[s] - p["entry"])
                        for s, p in self.account.positions.items()
                        if p["q"]
                    ),
                    ZERO,
                )
                old_quantity = self.account.positions[order["symbol"]]["q"]
                new_quantity = projected[order["symbol"]]
                post_fill_equity = hypothetical - fee - abs(q) * abs(fillprice - price)
                increasing_or_reversing = (
                    abs(new_quantity) > abs(old_quantity)
                    or old_quantity * new_quantity <= 0
                )
                concentration_failure = (
                    increasing_or_reversing
                    and abs(new_quantity) * price > D(".25") * post_fill_equity
                )
                if concentration_failure:
                    result = {"fill": False, "reason": "fill_drift_concentration"}
                elif (
                    not q
                    or reserve * (1 + D(".02") + self.fee + self.slip) + fee
                    > hypothetical
                ):
                    result = {"fill": False, "reason": "fill_drift_reserve"}
                else:
                    e = {
                        "id": identity,
                        "schema": self.account.mode,
                        "kind": "fill",
                        "known_ms": t,
                        "effective_ms": t,
                        "symbol": order["symbol"],
                        "quantity": str(q),
                        "price": str(fillprice),
                        "fee": str(fee),
                        "order_id": oid,
                        "created_ms": order["created_ms"],
                        "expires_ms": order["expires_ms"],
                    }
                    self.account.apply(e)
                    order["remaining"] -= q
                    order["status"] = "partial" if order["remaining"] else "filled"
                    if not order["remaining"]:
                        del self.pending[oid]
                    result = {
                        "fill": True,
                        "quantity": str(q),
                        "price": str(fillprice),
                        "fee": str(fee),
                        "slippage_cost": str(abs(q) * abs(fillprice - price)),
                        "gross_at_fill_prices": str(
                            sum(
                                (
                                    abs(projected[s]) * marks[s]
                                    for s in projected
                                    if projected[s]
                                ),
                                ZERO,
                            )
                            / hypothetical
                        ),
                    }
        elif kind == "expiry":
            expired = []
            for oid, o in list(self.pending.items()):
                if o["expires_ms"] <= t:
                    o["status"] = "expired"
                    del self.pending[oid]
                    expired.append(oid)
            result = {"expired": expired}
        elif kind in ("valuation", "proxy_settlement", "verified_settlement"):
            self.account.apply(command)
        else:
            self.account.halted = True
            raise ValueError("unknown command kind")
        self.last_ms = t
        self.action_ids[identity] = fingerprint
        previous = self.actions[-1]["chain"] if self.actions else "0" * 64
        record = {
            "command": command,
            "result": result,
            "account_hash": digest(self.account.state()),
            "previous": previous,
        }
        record["chain"] = digest(record)
        self.actions.append(record)
        return result

    def propose_weights(self, identity, t, weights):
        equity = self.account.equity
        targets = {
            s: (equity * D(str(w)) / self.account.prices[s]).quantize(
                D(".000001"), rounding=ROUND_DOWN
            )
            for s, w in weights.items()
        }
        return self.act(
            {
                "id": identity,
                "kind": "proposal",
                "known_ms": t,
                "targets": {s: str(q) for s, q in targets.items()},
                "snapshot": digest(self.account.state()),
            }
        )

    def checkpoint(self):
        return {
            "symbols": list(self.account.symbols),
            "mode": self.account.mode,
            "initial": str(self.account.initial),
            "cost_multiplier": self.cost_multiplier,
            "actions": deepcopy(self.actions),
            "account": self.account.checkpoint(),
            "pending": deepcopy(self.pending),
            "orders": deepcopy(self.orders),
            "last_ms": self.last_ms,
        }

    @classmethod
    def restore(cls, checkpoint):
        engine = cls(
            checkpoint["symbols"],
            checkpoint["mode"],
            checkpoint["initial"],
            checkpoint["cost_multiplier"],
        )
        for row in checkpoint["actions"]:
            engine.act(row["command"])
            if engine.actions[-1] != row:
                raise ValueError("tampered engine journal")
        engine.account.halted = checkpoint["account"]["state"]["halted"]
        if engine.checkpoint() != checkpoint:
            raise ValueError("engine checkpoint mismatch")
        return engine
