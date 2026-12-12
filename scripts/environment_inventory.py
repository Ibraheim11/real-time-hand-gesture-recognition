"""Record exact installed distributions and their declared transitive dependencies."""

import importlib.metadata
import json
import platform
import sys
from pathlib import Path


def inventory() -> dict:
    packages = []
    for distribution in importlib.metadata.distributions():
        metadata = distribution.metadata
        license_name = (
            metadata.get("License-Expression") or metadata.get("License") or "not declared"
        )
        packages.append(
            {
                "name": metadata["Name"],
                "version": distribution.version,
                "license_metadata": license_name.splitlines()[0][:200],
                "requires": distribution.requires or [],
            }
        )
    return {
        "python": platform.python_version(),
        "interpreter": sys.executable,
        "platform": platform.platform(),
        "machine": platform.machine(),
        "packages": sorted(packages, key=lambda p: p["name"].lower()),
    }


if __name__ == "__main__":
    result = inventory()
    Path("reports/evidence/m1-installed-packages.json").write_text(
        json.dumps(result, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "python": result["python"],
                "interpreter": result["interpreter"],
                "distribution_count": len(result["packages"]),
            }
        )
    )
