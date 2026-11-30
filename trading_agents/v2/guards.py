"""Fail-closed offline capability boundary. No exchange transport is installed."""

import sys
from contextlib import contextmanager
from typing import Literal
from .contracts import Contract


class ExecutionMode(Contract):
    mode: Literal["replay", "shadow", "test"] = "replay"
    test_enabled: Literal[False] = False
    network_enabled: Literal[False] = False
    signing_enabled: Literal[False] = False

    def validate_runtime(self):
        if self.mode == "test":
            raise PermissionError("testnet execution is unimplemented and disabled")

    def authorize(self, operation):
        self.validate_runtime()
        if operation not in ("read_local", "simulate", "write_artifact"):
            raise PermissionError("capability denied: " + str(operation))


@contextmanager
def offline_runtime(mode):
    """Trusted-code guard, not a sandbox for hostile/native extension code.

    Python audit hooks cannot be removed; an inactive closure is retained after
    this context. Threads share the guard. CLI uses one context per process.
    """
    mode.validate_runtime()
    state = {"active": True}

    def audit(event, args):
        if state["active"] and (
            event.startswith("socket.")
            or event
            in (
                "subprocess.Popen",
                "os.system",
                "os.posix_spawn",
                "os.spawn",
                "pty.spawn",
            )
        ):
            raise PermissionError("offline V2 runtime: " + event)
        if state["active"] and event == "open" and args:
            name = str(args[0]).lower().replace("\\", "/")
            if any(
                x in name
                for x in (
                    ".env",
                    "/.aws/",
                    "/.ssh/",
                    "credentials",
                    "private_key",
                    "wallet",
                )
            ):
                raise PermissionError("credential-file access denied")

    sys.addaudithook(audit)
    try:
        yield
    finally:
        state["active"] = False
