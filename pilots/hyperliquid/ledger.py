"""Paper accounting primitives only. Production activation stays disabled in v1."""
from dataclasses import dataclass, field
import math


@dataclass
class PaperLedger:
    cash: float = 10000.
    quantity: float = 0.
    funding: float = 0.
    fees: float = 0.
    initial: float = 10000.
    settlements: dict = field(default_factory=dict)
    fills: dict = field(default_factory=dict)

    def equity(self, mark):
        if not math.isfinite(mark) or mark <= 0:
            raise ValueError('Invalid mark')
        return self.cash + self.quantity * mark

    def settle(self, event_id, hourly_rate, settlement_oracle):
        if settlement_oracle is None or not all(math.isfinite(x) for x in (hourly_rate, settlement_oracle)) or settlement_oracle <= 0:
            raise ValueError('Verified settlement oracle required; no mark/current-oracle substitution')
        args = (hourly_rate, settlement_oracle)
        if event_id in self.settlements:
            if self.settlements[event_id] != args:
                raise ValueError('Conflicting settlement retry')
            return 0.
        payment = -self.quantity * settlement_oracle * hourly_rate
        self.cash += payment; self.funding += payment; self.settlements[event_id] = args
        return payment

    def rebalance(self, event_id, weight, bid, ask, mark, cost_bps=6):
        values = (weight, bid, ask, mark, cost_bps)
        if not all(math.isfinite(x) for x in values) or min(bid, ask, mark) <= 0 or ask < bid or abs(weight) > .5 or cost_bps < 0:
            raise ValueError('Invalid simulated fill inputs')
        if event_id in self.fills:
            if self.fills[event_id]['inputs'] != values:
                raise ValueError('Conflicting fill retry')
            return None
        equity = self.equity(mark)
        if equity <= 0:
            raise ValueError('Nonpositive equity; halt')
        midpoint = (bid+ask)/2; cost = cost_bps/10000
        # Fixed all-in midpoint cost, matching the candidate's six-basis-point assumption.
        # Solve q*mark = w * (E - (q-q0)*(mid-mark) - c*mid*abs(q-q0)).
        target = weight*equity/mark
        for _ in range(100):
            direction = 1 if target-self.quantity >= 0 else -1
            a = midpoint-mark+cost*midpoint*direction
            q = weight*(equity+self.quantity*a)/(mark+weight*a)
            if abs(q-target) < 1e-12:
                break
            target = q
        delta = q-self.quantity; fee = cost*midpoint*abs(delta)
        self.cash -= delta*midpoint+fee; self.quantity = q; self.fees += fee
        if abs(q*mark/self.equity(mark)-weight) > 1e-9:
            raise ValueError('Post-cost exposure invariant failed')
        result = {'inputs':values, 'delta':delta, 'fee':fee, 'quantity':q, 'equity':self.equity(mark)}
        self.fills[event_id] = result
        return result
