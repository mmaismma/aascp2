import json
import subprocess
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "pip-audit-comparison.md"

SEVERITIES = ("critical", "high", "medium", "low")


def run_audit(requirements_file: str) -> dict:
    result = subprocess.run(
        ["pip-audit", "-r", requirements_file, "--format", "json"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if not result.stdout.strip():
        return {"dependencies": [], "vulns": []}
    return json.loads(result.stdout)


def count_severity(report: dict) -> Counter:
    counts = Counter({key: 0 for key in SEVERITIES})
    for dep in report.get("dependencies", []):
        for vuln in dep.get("vulns", []):
            aliases = " ".join(vuln.get("aliases", []))
            desc = f"{vuln.get('description', '')} {aliases}".lower()
            if "critical" in desc:
                counts["critical"] += 1
            elif "high" in desc:
                counts["high"] += 1
            elif "medium" in desc:
                counts["medium"] += 1
            else:
                counts["low"] += 1
    return counts


def total(counter: Counter) -> int:
    return sum(counter.values())


def markdown_table(base: Counter, pinned: Counter) -> str:
    reduction = total(base) - total(pinned)
    lines = [
        "# pip-audit CVE Comparison",
        "",
        "| Profile | Critical | High | Medium | Low | Total |",
        "|---|---:|---:|---:|---:|---:|",
        f"| Unpinned baseline (`requirements.txt`) | {base['critical']} | {base['high']} | {base['medium']} | {base['low']} | {total(base)} |",
        f"| Hardened pinned (`requirements_pinned.txt`) | {pinned['critical']} | {pinned['high']} | {pinned['medium']} | {pinned['low']} | {total(pinned)} |",
        "",
        f"**Total reduction:** {reduction}",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    baseline = count_severity(run_audit("requirements.txt"))
    hardened = count_severity(run_audit("requirements_pinned.txt"))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(markdown_table(baseline, hardened), encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
