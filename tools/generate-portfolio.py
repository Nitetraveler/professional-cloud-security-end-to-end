#!/usr/bin/env python3

import json
import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
R = json.loads(
    (ROOT / "reports/security-summary.json").read_text()
)

OUT = ROOT / "portfolio"

BG = "#0B1220"
PANEL = "#152238"
WHITE = "#F1F5F9"
MUTED = "#94A3B8"
BLUE = "#38BDF8"
GREEN = "#34D399"
RED = "#F87171"
AMBER = "#FBBF24"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 12,
    "text.color": WHITE,
    "axes.labelcolor": MUTED,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "axes.edgecolor": PANEL
})

def base(number, title, subtitle):
    fig = plt.figure(figsize=(14, 8), facecolor=BG)

    fig.text(.06, .94,
             f"PROFESSIONAL CLOUD SECURITY I  /  {number:02d}",
             color=BLUE, fontsize=11, weight="bold")

    fig.text(.06, .875, title,
             fontsize=25, weight="bold")

    fig.text(.06, .825, subtitle,
             fontsize=12, color=MUTED)

    fig.text(.06, .045,
             "TARIQ HUSSAIN  |  CLOUD SECURITY PORTFOLIO",
             fontsize=10, color=MUTED)

    fig.text(.94, .045,
             "03 DEC 2026",
             fontsize=10, color=MUTED, ha="right")

    return fig

def save(fig, category, number, slug):
    folder = OUT / category
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / f"{number:02d}-{slug}.png"

    fig.savefig(path, dpi=160, facecolor=BG)
    plt.close(fig)

    print(f"PASS: {path.relative_to(ROOT)}")

def diagram(number, slug, title, subtitle,
            nodes, links, category="architecture"):

    fig = base(number, title, subtitle)

    ax = fig.add_axes([.05, .12, .90, .65])
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6)
    ax.axis("off")

    for i, j, label, color in links:
        x1, y1, _, _ = nodes[i]
        x2, y2, _, _ = nodes[j]

        ax.annotate(
            "", xy=(x2, y2), xytext=(x1, y1),
            arrowprops=dict(
                arrowstyle="-|>",
                color=color,
                lw=2,
                shrinkA=65,
                shrinkB=65
            )
        )

        ax.text(
            (x1+x2)/2, (y1+y2)/2+.23,
            label, color=color, fontsize=10,
            ha="center",
            bbox=dict(facecolor=BG, edgecolor="none", pad=2)
        )

    for x, y, label, color in nodes:
        box = FancyBboxPatch(
            (x-1.28, y-.57), 2.56, 1.14,
            boxstyle="round,pad=0.08",
            facecolor=PANEL,
            edgecolor=color,
            linewidth=1.6
        )

        ax.add_patch(box)

        ax.text(
            x, y, label,
            ha="center", va="center",
            fontsize=12, weight="bold"
        )

    save(fig, category, number, slug)

def bars(number, slug, title, subtitle,
         labels, before, after=None,
         unit="Count", category="analytics"):

    fig = base(number, title, subtitle)
    ax = fig.add_axes([.18, .20, .74, .54])

    ax.set_facecolor(BG)

    y = list(range(len(labels)))

    if after is None:
        b = ax.barh(y, before, color=BLUE, height=.48)
        ax.bar_label(b, padding=7, color=WHITE, fmt="%g")
    else:
        b1 = ax.barh(
            [v-.17 for v in y], before,
            height=.30, color=RED, label="Before"
        )
        b2 = ax.barh(
            [v+.17 for v in y], after,
            height=.30, color=GREEN, label="After"
        )

        ax.bar_label(b1, padding=6, color=WHITE, fmt="%g")
        ax.bar_label(b2, padding=6, color=GREEN, fmt="%g")

        ax.legend(
            facecolor=PANEL, edgecolor=PANEL,
            labelcolor=WHITE, loc="lower right"
        )

    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel(unit)

    values = before + (after or [])
    ax.set_xlim(0, max(values + [1])*1.24)

    ax.grid(axis="x", alpha=.13)
    ax.set_axisbelow(True)

    for spine in ax.spines.values():
        spine.set_visible(False)

    save(fig, category, number, slug)

def cards(number, slug, title, subtitle,
          entries, category="summary"):

    fig = base(number, title, subtitle)

    count = len(entries)
    columns = 3 if count > 4 else 2
    rows = (count + columns - 1)//columns

    width = .88/columns
    height = .61/rows

    for i, (value, label, detail, color) in enumerate(entries):
        col = i % columns
        row = i // columns

        x = .06 + col*width
        y = .77 - (row+1)*height

        box = FancyBboxPatch(
            (x, y+.015),
            width-.015, height-.025,
            transform=fig.transFigure,
            boxstyle="round,pad=0.005",
            facecolor=PANEL,
            edgecolor=color,
            linewidth=1.2
        )

        fig.add_artist(box)

        fig.text(
            x+.018, y+height*.68,
            str(value), color=color,
            fontsize=25, weight="bold"
        )

        fig.text(
            x+.018, y+height*.43,
            label, fontsize=12, weight="bold"
        )

        fig.text(
            x+.018, y+height*.19,
            textwrap.fill(detail, 36),
            fontsize=10, color=MUTED
        )

    save(fig, category, number, slug)

# =====================================================
# 01–08: ARCHITECTURE
# =====================================================

diagram(
    1, "end-to-end-architecture",
    "End-to-End Cloud Security Architecture",
    "Local Ubuntu laboratory with isolated security services",
    [
        (1.5, 3, "Security\noperator", BLUE),
        (5.8, 5, "OpenBao\nTransit + KV", GREEN),
        (5.8, 3, "Kubernetes\nshop namespace", BLUE),
        (5.8, 1, "MinIO\nSSE-S3", GREEN),
        (10.3, 3, "Security gate\nTrivy + evidence", AMBER)
    ],
    [
        (0,1,"Identity",BLUE),
        (0,2,"Deploy",BLUE),
        (0,3,"Storage",BLUE),
        (1,2,"Secret delivery",GREEN),
        (2,4,"Assurance",GREEN)
    ]
)

diagram(
    2, "iac-remediation",
    "Infrastructure-as-Code Security",
    "Static Terraform analysis and remediation workflow",
    [
        (1.5,3,"Insecure\nTerraform",RED),
        (4.5,3,"Trivy\n8 findings",AMBER),
        (7.5,3,"Remediated\nTerraform",BLUE),
        (10.5,3,"0 HIGH /\nCRITICAL",GREEN)
    ],
    [(0,1,"Scan",RED),(1,2,"Fix",BLUE),(2,3,"Rescan",GREEN)]
)

diagram(
    3, "storage-architecture",
    "Encrypted Object Storage",
    "Least-privilege identities and private storage buckets",
    [
        (1.5,4.7,"Analyst\nread only",BLUE),
        (1.5,1.3,"App writer\nwrite only",BLUE),
        (6,4.7,"finance-reports\nSSE-S3",GREEN),
        (6,1.3,"app-logs\nPrivate",GREEN),
        (10.4,3,"Anonymous\nHTTP 403",RED)
    ],
    [(0,2,"Read",GREEN),(1,3,"Write",GREEN),
     (4,2,"Denied",RED),(4,3,"Denied",RED)]
)

diagram(
    4, "openbao-architecture",
    "Secrets and Cryptographic Services",
    "Scoped AppRole identity, KV secrets and Transit keys",
    [
        (1.5,3,"AppRole\nidentity",BLUE),
        (5.8,3,"OpenBao\npolicy engine",GREEN),
        (10.3,4.8,"KV v2\nshop/db",GREEN),
        (10.3,3,"Transit\nshop-key",GREEN),
        (10.3,1.2,"Finance KV\nDenied",RED)
    ],
    [(0,1,"Authenticate",BLUE),(1,2,"Read",GREEN),
     (1,3,"Encrypt/decrypt",GREEN),(1,4,"403",RED)]
)

diagram(
    5, "container-build",
    "Hardened Container Build",
    "Runtime minimization and non-root execution",
    [
        (1.5,3,"Python\nAlpine",BLUE),
        (4.5,3,"Install\ndependencies",BLUE),
        (7.5,3,"Remove pip\nand build tools",AMBER),
        (10.5,3,"UID 10001\nHardened API",GREEN)
    ],
    [(0,1,"Build",BLUE),(1,2,"Minimize",BLUE),
     (2,3,"Validate",GREEN)]
)

diagram(
    6, "kubernetes-architecture",
    "Kubernetes Workload Security",
    "Restricted Pod Security and segmented service access",
    [
        (1.5,4.5,"Frontend\nAuthorized",BLUE),
        (1.5,1.5,"Intruder\nUnauthorized",RED),
        (6,3,"shop-api\nTCP 8080",GREEN),
        (10.4,3,"Mounted\nDB secret",GREEN)
    ],
    [(0,2,"Allowed",GREEN),(1,2,"Denied",RED),
     (2,3,"Read file",GREEN)]
)

diagram(
    7, "incident-response",
    "Incident Response Workflow",
    "Detection, containment, credential rotation and recovery",
    [
        (1.5,3,"5 denied\nrequests",RED),
        (4.5,3,"Revoke\nidentity",AMBER),
        (7.5,3,"Rotate\ncredential",BLUE),
        (10.5,3,"Verified\nrecovery",GREEN)
    ],
    [(0,1,"Detect",RED),(1,2,"Contain",BLUE),
     (2,3,"Recover",GREEN)]
)

diagram(
    8, "envelope-encryption",
    "Envelope Encryption Architecture",
    "Client-side ciphertext plus Transit-wrapped data key",
    [
        (1.5,3,"Synthetic\nreport",BLUE),
        (5.8,4.7,"Local AES\nEncryption",GREEN),
        (5.8,1.3,"OpenBao\nData key",BLUE),
        (10.3,4.7,"q2-report.enc\n80 bytes",GREEN),
        (10.3,1.3,"q2-report.key\n89 bytes",GREEN)
    ],
    [(0,1,"Plaintext",BLUE),(2,1,"Data key",BLUE),
     (1,3,"Ciphertext",GREEN),(2,4,"Wrapped key",GREEN)]
)

# =====================================================
# 09–16: ACTUAL SECURITY ANALYTICS
# =====================================================

S = R["scans"]
labels = ["Terraform", "Kubernetes", "Dockerfile", "Image"]

bars(
    9, "findings-before-after",
    "Security Findings Before and After",
    "Measured HIGH and CRITICAL scanner findings",
    labels,
    [v["before"] for v in S.values()],
    [v["after"] for v in S.values()]
)

bars(
    10, "critical-findings",
    "CRITICAL Findings Remediation",
    "Measured CRITICAL findings across four scan categories",
    labels,
    [v["critical_before"] for v in S.values()],
    [v["critical_after"] for v in S.values()]
)

bars(
    11, "high-findings",
    "HIGH Severity Findings Remediation",
    "Measured HIGH severity findings across four scan categories",
    labels,
    [v["high_before"] for v in S.values()],
    [v["high_after"] for v in S.values()]
)

sizes = [
    round(x["size_bytes"]/1_000_000, 2)
    for x in R["images"]
]

reduction = (1-sizes[1]/sizes[0])*100

bars(
    12, "image-size",
    "Container Image Optimization",
    f"Measured image size reduction: {reduction:.2f}%",
    ["Insecure image", "Hardened image"],
    sizes, unit="Decimal MB"
)

bars(
    13, "validator-comparison",
    "Final Validator Comparison",
    "Original preserved; compatibility-aware validation passed",
    ["Original", "Compatibility-aware"],
    [R["original_validator"]["passed"],
     R["compatible_validator"]["passed"]],
    unit="Passed checks out of 28"
)

G = R["security_gate_scenarios"]

bars(
    14, "security-gate-scenarios",
    "Automated Security Gate Scenarios",
    "Expected negative-test control failures are shown",
    ["Secure", "Insecure", "Image only",
     "Storage regression", "Restored"],
    [x["failed"] for x in G.values()],
    unit="Rejected controls out of 8"
)

cards(
    15, "incident-recovery-metrics",
    "Incident Response Measurements",
    "Measured interval from first denial to verified recovery",
    [
        (R["incident"]["denials"],"Denied requests",
         "Audit-based detection",RED),
        (f'{R["incident"]["elapsed_seconds"]:.2f}s',
         "Verified recovery","First denial to recovery",GREEN),
        (R["incident"]["credential_version"],
         "Credential version","Rotated KV credential",BLUE),
        ("403","Revoked access","Unauthorized token denied",GREEN)
    ], category="analytics"
)

cards(
    16, "workload-health",
    "Final Workload Health",
    "Observed Kubernetes runtime status",
    [
        ("3/3","Ready workloads","All running",GREEN),
        ("0","Container restarts","Final observation",GREEN),
        (R["network_policy_count"],
         "Network policies","Ingress and egress",BLUE),
        ("10001","Runtime UID","Non-root application",GREEN)
    ], category="analytics"
)

# =====================================================
# 17–24: SECURITY CONTROLS
# =====================================================

cards(
    17, "storage-iam",
    "Object Storage IAM Controls",
    "Least privilege and incident containment",
    [
        ("READ","Analyst policy","Finance reports only",BLUE),
        ("WRITE","App writer","Application logs only",BLUE),
        ("403","Anonymous requests","Private buckets",GREEN),
        ("DISABLED","Analyst identity","Incident containment",AMBER)
    ], category="security"
)

cards(
    18, "rbac-controls",
    "Kubernetes RBAC Controls",
    "Direct API authorization tests",
    [
        ("ALLOW","Patch deployments","Scoped deployer role",GREEN),
        ("ALLOW","Read pod logs","Operational visibility",GREEN),
        ("DENY","Read secrets","Direct API access denied",RED),
        ("DENY","Create pod exec","Unauthorized operation",RED)
    ], category="security"
)

cards(
    19, "encryption-controls",
    "Encryption Control Coverage",
    "Object storage, Kubernetes datastore and client-side encryption",
    [
        ("SSE-S3","Object storage","Server-side encryption",GREEN),
        ("ENABLED","K3s encryption","Secret datastore protection",GREEN),
        ("AES-256","Envelope encryption","Client-side CBC with PBKDF2",BLUE),
        ("v3","Transit key","AES-256-GCM key wrapping",GREEN)
    ], category="security"
)

cards(
    20, "restricted-workload",
    "Restricted Container Runtime",
    "Application workload security configuration",
    [
        ("10001","Non-root UID","Dedicated runtime identity",GREEN),
        ("ALL","Capabilities dropped","Least privilege",GREEN),
        ("RO","Root filesystem","Read-only runtime",GREEN),
        ("DEFAULT","Seccomp","RuntimeDefault profile",BLUE)
    ], category="security"
)

diagram(
    21, "ingress-isolation",
    "Ingress Micro-Segmentation",
    "Default deny with explicit frontend exception",
    [
        (1.5,4.5,"Frontend",BLUE),
        (1.5,1.5,"Intruder",RED),
        (6,3,"Ingress\npolicy",AMBER),
        (10.4,3,"shop-api",GREEN)
    ],
    [(0,2,"Allowed",GREEN),(1,2,"Denied",RED),
     (2,3,"TCP 8080",GREEN)],
    category="security"
)

diagram(
    22, "egress-isolation",
    "Egress Micro-Segmentation",
    "DNS and internal API preserved; external HTTP denied",
    [
        (1.5,3,"Frontend",BLUE),
        (5.8,3,"Egress\npolicy",AMBER),
        (10.3,4.8,"CoreDNS",GREEN),
        (10.3,3,"shop-api",GREEN),
        (10.3,1.2,"Internet",RED)
    ],
    [(0,1,"Evaluate",BLUE),(1,2,"TCP/UDP 53",GREEN),
     (1,3,"TCP 8080",GREEN),(1,4,"Denied",RED)],
    category="security"
)

cards(
    23, "credential-revocation",
    "Credential and Key Lifecycle",
    "Observed rotation and access revocation outcomes",
    [
        ("v2","DB credential","Rotation completed",GREEN),
        ("v3","Transit key","Data key rewrapped",GREEN),
        ("403","Envelope token","Decryption denied",GREEN),
        ("400","Leaked Secret ID","Login rejected",GREEN)
    ], category="security"
)

cards(
    24, "automated-gate",
    "Automated Security Gate",
    "Eight security controls with regression detection",
    [
        ("8/8","Secure deployment","Accepted",GREEN),
        ("4","Insecure failures","Expected rejection",RED),
        ("1","Storage regression","Detected",AMBER),
        ("8/8","Restored deployment","Accepted",GREEN)
    ], category="security"
)

# =====================================================
# 25–30: EXECUTIVE SUMMARY
# =====================================================

total_before = sum(v["before"] for v in S.values())
total_after = sum(v["after"] for v in S.values())

cards(
    25, "executive-dashboard",
    "Cloud Security Executive Dashboard",
    "Final measured laboratory outcomes",
    [
        ("8/8","Main tasks","Completed",GREEN),
        ("2/2","Challenges","Completed",GREEN),
        ("28/28","Compatible validator","Zero failures",GREEN),
        (f"{total_before} to {total_after}",
         "Scanner findings","HIGH and CRITICAL",GREEN),
        (f"{reduction:.2f}%","Image reduction",
         "Measured image size",BLUE),
        ("3/3","Healthy workloads","Zero restarts",GREEN)
    ]
)

cards(
    26, "challenge-outcomes",
    "Advanced Challenge Outcomes",
    "Envelope encryption and egress isolation",
    [
        ("v2 to v3","Key rewrap","Ciphertext unchanged",GREEN),
        ("403","Revoked token","No plaintext returned",GREEN),
        ("200","External HTTP before","Baseline established",BLUE),
        ("BLOCKED","External HTTP after","Egress restriction",GREEN)
    ]
)

cards(
    27, "validator-compatibility",
    "Transparent Validator Assessment",
    "Original and compatibility-aware results retained",
    [
        ("27/28","Original validator","One terminology mismatch",AMBER),
        ("28/28","Compatible validator","All checks passed",GREEN),
        ("PRIVATE","MinIO policy","Machine-readable status",GREEN),
        ("403","Anonymous HTTP","Actual access denied",GREEN)
    ]
)

cards(
    28, "assurance-limitations",
    "Laboratory Assurance Boundaries",
    "Transparent limitations of the security assessment",
    [
        ("STATIC","Terraform","No real AWS deployment",AMBER),
        ("DEV","OpenBao","Development mode only",AMBER),
        ("SYNTHETIC","Test data","No real customer data",BLUE),
        ("SCOPED","Revocation","Not irreversible key destruction",AMBER),
        ("FILE","DB secret","Delivery, not DB authentication",BLUE),
        ("HEURISTIC","Secret detection","ENV name-based check",AMBER)
    ]
)

cards(
    29, "evidence-assurance",
    "Evidence and Assurance",
    "Measured controls and preserved validation records",
    [
        ("28","Validation checks","Original and compatible",GREEN),
        ("5","Gate scenarios","Positive and negative tests",GREEN),
        ("4","Scan categories","Before and after evidence",BLUE),
        ("SHA256","Integrity","Validator and ciphertext hashes",BLUE)
    ]
)

cards(
    30, "project-completion",
    "Professional Cloud Security I",
    "Securing a cloud-native workload end to end",
    [
        ("100%","Technical objectives","8 tasks and 2 challenges",GREEN),
        ("28/28","Compatible validation","Original result: 27/28",GREEN),
        ("30","Portfolio graphics","Reproducible visual evidence",BLUE),
        ("2026","Project completion","Author: Tariq Hussain",BLUE)
    ]
)

files = sorted(OUT.rglob("*.png"))
assert len(files) == 30, len(files)

print("\n==============================================")
print(" ALL 30 PROFESSIONAL GRAPHICS GENERATED")
print(" AUTHOR: TARIQ HUSSAIN")
print("==============================================")
