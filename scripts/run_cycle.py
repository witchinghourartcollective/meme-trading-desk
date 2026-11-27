#!/usr/bin/env python3
"""
Main cycle runner – calls all 6 agents in sequence.
"""

from __future__ import annotations
import sys
from pathlib import Path
import yaml

# Allow importing agents
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))

from agents.scout import run_scout
from agents.audit import run_audit
from agents.analyst import run_analyst
from agents.risk import run_risk
from agents.executor import run_executor
from agents.logger import run_logger


def load_settings() -> dict:
    path = ROOT / "config" / "settings.yaml"
    with open(path) as f:
        return yaml.safe_load(f)


def main():
    settings = load_settings()
    print("Starting cycle...")

    scouted = run_scout(settings)
    print(f"Scout: {len(scouted)} candidates")

    audited = run_audit(scouted, settings)
    print(f"Audit: {len(audited)} survivors")

    scored = run_analyst(audited, settings)
    print(f"Analyst: {len(scored)} passed score")

    sized = run_risk(scored, settings)
    print(f"Risk: {len(sized)} sized")

    tickets = run_executor(sized, settings)
    print(f"Executor: {len(tickets)} tickets")

    report = run_logger(scouted, audited, scored, sized, tickets, settings)
    print("\n" + report)

    # Also write report to ledger for history
    report_path = ROOT / "ledger" / "last_report.txt"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report)


if __name__ == "__main__":
    main()
