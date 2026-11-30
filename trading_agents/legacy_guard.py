"""Keep historical synthetic/proxy experiments outside default financial paths."""
from functools import wraps

EVIDENCE_KIND = "legacy_synthetic_proxy"


class LegacyExperimentError(ValueError):
    """A legacy experiment was invoked without an explicit reproduction opt-in."""


def require_legacy_opt_in(allowed):
    if allowed is not True:
        raise LegacyExperimentError(
            "This legacy path uses synthetic/proxy rewards and is not a validated "
            "financial experiment. For explicit legacy reproduction only, use "
            "--legacy-synthetic (CLI) or allow_legacy_synthetic=True (BacktestEngine). "
            "See docs/v2/AUDIT.md."
        )


def legacy_backtest(function):
    """Gate public backtests before work starts and label every returned result."""
    @wraps(function)
    def guarded(self, *args, **kwargs):
        require_legacy_opt_in(self.allow_legacy_synthetic)
        result = function(self, *args, **kwargs)
        result["evidence_kind"] = EVIDENCE_KIND
        result["financial_performance_validated"] = False
        return result
    return guarded
