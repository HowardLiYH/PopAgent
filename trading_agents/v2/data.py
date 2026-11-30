"""Read-only manifest-verified normalized data loader."""

from pathlib import Path
from .contracts import MarketEvent, InstrumentMetadata
from .config import RunManifest
from .timing import ordered_events


def load_fixture(root):
    root = Path(root)
    manifest = RunManifest.model_validate_json((root / "manifest.json").read_bytes())
    manifest.verify(root)
    metadata = InstrumentMetadata.model_validate_json(
        (root / "metadata.json").read_bytes()
    )
    events = ordered_events(
        MarketEvent.model_validate_json(line)
        for line in (root / "events.jsonl").read_text().splitlines()
    )
    if not events:
        raise ValueError("empty fixture")
    for event in events:
        if (
            event.instrument != metadata.instrument
            or event.metadata_version != metadata.version
        ):
            raise ValueError("instrument metadata mismatch")
        if (
            metadata.available_ms > event.clock.known_ms
            or event.quality_flags != ("source_event_time_unknown",)
            and event.quality_flags
        ):
            raise ValueError("metadata unavailable or unsupported quality flag")
    return manifest, metadata, events
