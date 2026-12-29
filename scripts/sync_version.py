# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Andrés Valero (https://soyandresvalero.com)
"""Synchronize package version across src/ombra/__init__.py, pyproject.toml, and plugin.json."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SEMVER_RE = re.compile(r"^\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?$")


def sync_version(version: str, root: Path | None = None) -> list[str]:
    clean = version.strip()
    if not SEMVER_RE.match(clean):
        raise ValueError(f"Versión inválida: {version!r}. Usa formato SemVer (ej. 0.6.0).")

    repo_root = (root or Path(__file__).resolve().parents[1]).resolve()
    updated: list[str] = []

    init_file = repo_root / "src" / "ombra" / "__init__.py"
    if not init_file.exists():
        raise FileNotFoundError(f"No se encontró {init_file}")
    init_text = init_file.read_text(encoding="utf-8")
    new_init, count = re.subn(
        r'(__version__\s*=\s*["\'])([^"\']+)(["\'])',
        rf"\g<1>{clean}\g<3>",
        init_text,
        count=1,
    )
    if count != 1:
        raise RuntimeError(f"No se pudo actualizar __version__ en {init_file}")
    init_file.write_text(new_init, encoding="utf-8")
    updated.append(str(init_file))

    pyproject_file = repo_root / "pyproject.toml"
    if not pyproject_file.exists():
        raise FileNotFoundError(f"No se encontró {pyproject_file}")
    pyproject_text = pyproject_file.read_text(encoding="utf-8")
    new_pyproject, count = re.subn(
        r'(?m)^(version\s*=\s*["\'])([^"\']+)(["\'])',
        rf"\g<1>{clean}\g<3>",
        pyproject_text,
        count=1,
    )
    if count != 1:
        raise RuntimeError(f"No se pudo actualizar version en {pyproject_file}")
    pyproject_file.write_text(new_pyproject, encoding="utf-8")
    updated.append(str(pyproject_file))

    plugin_file = repo_root / ".claude-plugin" / "plugin.json"
    if not plugin_file.exists():
        raise FileNotFoundError(f"No se encontró {plugin_file}")
    plugin_data = json.loads(plugin_file.read_text(encoding="utf-8"))
    plugin_data["version"] = clean
    plugin_file.write_text(
        json.dumps(plugin_data, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    updated.append(str(plugin_file))

    return updated


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Propaga una versión SemVer a __init__.py, pyproject.toml y plugin.json."
    )
    parser.add_argument("version", help="Nueva versión SemVer (ej. 0.6.0)")
    args = parser.parse_args(argv)

    updated = sync_version(args.version)
    print(f"Versión sincronizada a {args.version.strip()} en:")
    for path in updated:
        print(f"  - {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
