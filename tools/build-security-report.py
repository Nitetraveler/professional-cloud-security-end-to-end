#!/usr/bin/env python3

import json
import re
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[1]
E = ROOT / "evidence"

def load(name):
    return json.loads((E / name).read_text())

def findings(name, category):
    data = load(name)
    return [
        item
        for result in data.get("Results", [])
        for item in result.get(category, []) or []
        if item.get("Severity") in ("HIGH", "CRITICAL")
    ]

def validation(name):
    text = (E / name).read_text()
    match = re.search(
        r"Passed:\s*(\d+)\s+Failed:\s*(\d+)", text
    )
    assert match, name
    return {
        "passed": int(match[1]),
        "failed": int(match[2])
    }

scans = {}

for label, before, after, category in [
    ("terraform", "task1-iac-before.json",
     "task1-iac-after.json", "Misconfigurations"),
    ("kubernetes", "task1-k8s-before.json",
     "task1-k8s-after.json", "Misconfigurations"),
    ("dockerfile", "task4-dockerfile-before.json",
     "task4-dockerfile-after.json", "Misconfigurations"),
    ("image", "task4-image-before.json",
     "task4-image-after.json", "Vulnerabilities")
]:
    b = findings(before, category)
    a = findings(after, category)

    scans[label] = {
        "before": len(b),
        "after": len(a),
        "critical_before": sum(
            x["Severity"] == "CRITICAL" for x in b
        ),
        "high_before": sum(
            x["Severity"] == "HIGH" for x in b
        ),
        "critical_after": sum(
            x["Severity"] == "CRITICAL" for x in a
        ),
        "high_after": sum(
            x["Severity"] == "HIGH" for x in a
        )
    }

gates = {
    label: validation(filename)
    for label, filename in [
        ("secure", "task8-gate-good.txt"),
        ("insecure", "task8-gate-bad.txt"),
        ("insecure_image", "task8-gate-bad-image-only.txt"),
        ("storage_regression",
         "task8-gate-storage-regression.txt"),
        ("restored", "task8-gate-restored.txt")
    ]
}

incident_findings = json.loads(
    (ROOT / "ir/findings.json").read_text()
)

accessor = "sha256:b4f2a60fa1c2f588"

incident = next(
    x for x in incident_findings
    if x["accessor"] == accessor
)

recovery = (
    E / "task7-recovery-time.txt"
).read_text().strip()

def timestamp(value):
    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )

elapsed = (
    timestamp(recovery) -
    timestamp(incident["first_seen"])
).total_seconds()

report = {
    "project": "Professional Cloud Security I",
    "author": "Tariq Hussain",
    "date": "2026-12-03",
    "main_tasks_completed": 8,
    "main_tasks_total": 8,
    "challenges_completed": 2,
    "challenges_total": 2,
    "original_validator": validation(
        "original-validator-results.txt"
    ),
    "compatible_validator": validation(
        "compatible-validator-results.txt"
    ),
    "scans": scans,
    "security_gate_scenarios": gates,
    "images": load("final-image-metrics.json"),
    "workloads": load("final-workload-metrics.json"),
    "network_policy_count": len(
        load("final-networkpolicies.json")["items"]
    ),
    "transit": load("final-transit-metrics.json"),
    "incident": {
        "denials": incident["denials"],
        "first_denial": incident["first_seen"],
        "verified_recovery": recovery,
        "elapsed_seconds": round(elapsed, 2),
        "credential_version": load(
            "task7-rotation-metadata.json"
        )["current_version"]
    },
    "storage": {
        "encryption": "SSE-S3",
        "anonymous_http_status": 403,
        "app_logs_permission": load(
            "minio-anonymous-policy.json"
        )["permission"]
    },
    "egress": {
        "external_http_before": 200,
        "external_http_after": "blocked",
        "internal_api": "allowed",
        "dns": "allowed",
        "intruder_api": "blocked"
    },
    "limitations": [
        "Original validator MinIO terminology mismatch",
        "Terraform evaluated through static analysis",
        "OpenBao development-mode laboratory deployment",
        "Synthetic data and credentials",
        "Database secret delivery tested without a real database",
        "Envelope revocation is not irreversible key destruction",
        "Environment variable secret detection is heuristic"
    ]
}

assert report["compatible_validator"] == {
    "passed": 28, "failed": 0
}

assert report["network_policy_count"] == 5

assert all(
    p["ready"] and p["phase"] == "Running"
    for p in report["workloads"]
)

assert all(
    s["after"] == 0
    for s in scans.values()
)

output = ROOT / "reports/security-summary.json"

output.write_text(
    json.dumps(report, indent=2) + "\n"
)

print(json.dumps(report, indent=2))
print("\nPASS: Consolidated security report generated")
