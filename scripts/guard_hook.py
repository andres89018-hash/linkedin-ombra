# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Claude Code PreToolUse hook backed by ombra.security_guard."""

from __future__ import annotations

import json
import sys
from pathlib import Path

SRC_DIR = Path(__file__).resolve().parent.parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ombra.security_guard import audit_action  # noqa: E402


def main() -> int:
    raw = sys.stdin.read()
    if not raw.strip():
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return 0
    if not isinstance(payload, dict):
        return 0

    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    parts = [
        str(tool_input.get("command", "")).strip(),
        str(tool_input.get("file_path", "")).strip(),
        str(payload.get("tool_name", "")).strip(),
    ]
    combined = " ".join(p for p in parts if p)
    if not combined:
        return 0

    result = audit_action(combined)
    decision = result.get("decision", "allow")
    if decision in ("deny", "ask"):
        reason = "; ".join(result.get("reasons", []))
        out = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": decision,
                "permissionDecisionReason": reason,
            },
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
        print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
