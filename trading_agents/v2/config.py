"""Versioned experiment settings and immutable run/data manifests."""

from typing import Annotated, Literal
from pydantic import Field, model_validator
from .contracts import Contract, Digest, Exact, Millis, Name
from .guards import ExecutionMode
from .provenance import file_digest


class ChronologicalSplit(Contract):
    train_start_ms: Millis
    validation_start_ms: Millis
    test_start_ms: Millis
    test_end_ms: Millis

    @model_validator(mode="after")
    def chronological(self):
        if (
            not self.train_start_ms
            < self.validation_start_ms
            < self.test_start_ms
            < self.test_end_ms
        ):
            raise ValueError("strict chronological split required")
        return self


class ExperimentConfig(Contract):
    schema_version: Literal["2.2.1"] = "2.2.1"
    run_id: Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9-]{2,100}$")]
    purpose: Literal[
        "engineering", "exploratory", "confirmatory", "synthetic", "shadow"
    ]
    execution: ExecutionMode
    seed: Annotated[int, Field(ge=0, strict=True)]
    target_id: Literal["mark_return_4h", "mark_return_1h", "mark_up_4h"]
    split: ChronologicalSplit
    primary_metric: Literal["mse", "brier", "engineering_reconciliation"]
    comparison_rule: Name
    baselines: tuple[Name, ...]
    loss_scale: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    loss_clip: Annotated[float, Field(gt=0, allow_inf_nan=False)]
    fee_rate: Annotated[Exact, Field(ge=0)]
    slippage_rate: Annotated[Exact, Field(ge=0)]
    latency_ms: Millis
    allow_estimated_availability: bool = False
    frozen_before_evaluation: bool

    @model_validator(mode="after")
    def claims(self):
        self.execution.validate_runtime()
        if not self.baselines or len(set(self.baselines)) != len(self.baselines):
            raise ValueError("unique predeclared baselines required")
        if (
            self.purpose in ("confirmatory", "shadow")
            and self.allow_estimated_availability
        ):
            raise ValueError(
                "estimated historical availability disallows prospective/confirmatory claims"
            )
        if (
            self.purpose in ("confirmatory", "synthetic")
            and not self.frozen_before_evaluation
        ):
            raise ValueError("freeze protocol before evaluating")
        if self.purpose == "shadow" and self.execution.mode != "shadow":
            raise ValueError("shadow identity needs shadow mode")
        if self.target_id == "mark_up_4h" and self.primary_metric != "brier":
            raise ValueError("direction probability requires proper probability score")
        return self


class Artifact(Contract):
    path: Name
    sha256: Digest
    size_bytes: Annotated[int, Field(ge=0, strict=True)]

    @model_validator(mode="after")
    def safe_path(self):
        from pathlib import PurePosixPath

        p = PurePosixPath(self.path)
        if (
            p.is_absolute()
            or ".." in p.parts
            or "\\" in self.path
            or str(p) != self.path
            or self.path == "."
        ):
            raise ValueError("relative normalized artifact path required")
        return self

    def verify(self, root):
        from pathlib import Path

        base = Path(root).resolve()
        path = (base / self.path).resolve()
        if not path.is_relative_to(base) or not path.is_file():
            raise ValueError("missing/outside artifact")
        if path.stat().st_size != self.size_bytes or file_digest(path) != self.sha256:
            raise ValueError("artifact integrity mismatch")


class RunManifest(Contract):
    schema_version: Literal["2.2.1"] = "2.2.1"
    run_id: Name
    config_sha256: Digest
    source_revision: Annotated[str, Field(pattern=r"^[a-f0-9]{40}$")]
    source_tree_sha256: Digest
    dependency_versions: tuple[Name, ...]
    seed: Annotated[int, Field(ge=0, strict=True)]
    ordering: Literal["received,event,source,event_id/strict-before"]
    availability_basis: Literal["observed", "estimated", "synthetic", "mixed"]
    dataset: tuple[Artifact, ...]
    artifacts: tuple[Artifact, ...]
    limitations: tuple[Name, ...]

    @model_validator(mode="after")
    def unique_paths(self):
        paths = [a.path for a in (*self.dataset, *self.artifacts)]
        if len(set(paths)) != len(paths):
            raise ValueError("duplicate artifact paths")
        if not self.dataset or not self.dependency_versions:
            raise ValueError("data and dependency provenance required")
        return self

    def verify(self, root):
        for artifact in (*self.dataset, *self.artifacts):
            artifact.verify(root)
