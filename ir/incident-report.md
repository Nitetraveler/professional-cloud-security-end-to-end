# Security Incident Report

**Incident ID:** SECLAB-IR-001
**Author:** Tariq Hussain
**Classification:** Simulated credential compromise
**Severity:** High
**Status:** Contained and recovered

## 1. Executive Summary

A simulated compromised OpenBao AppRole Secret ID
was used to authenticate as the shop-app workload.

Audit analysis detected 5
unauthorized requests and one successful read of
the scoped application credential.

Least-privilege policies prevented access to
protected finance and administrative resources.

## 2. Incident Timeline (UTC)

| Event | Timestamp |
|---|---|
| First recorded denial | 2026-12-03T14:57:28.341064853Z |
| Last recorded denial | 2026-12-03T14:57:28.395681352Z |
| Containment completed | 2026-12-03T14:58:45Z |
| Credential rotated | 2026-12-03T14:58:52.744865662Z |
| Recovery verified | 2026-12-03T15:01:01Z |

## 3. Detection and Indicators

- Authentication method: AppRole
- Affected role: shop-app
- Session fingerprint: b4f2a60fa1c2f588
- Unauthorized requests: 5
- Detection threshold: three permission denials
- Detection source: OpenBao file audit device

### Denied resource paths

- `secret/data/finance/bank`
- `secret/data/finance/payroll`
- `sys/auth`
- `sys/policies/acl/shop-app`
- `transit/keys/shop-key`

## 4. Impact Assessment

The scoped application credential was accessible
and was therefore treated as exposed.

Observed finance and administrative access attempts
were denied.

No production credentials or actual customer data
were involved.

## 5. Containment

- Revoked the compromised token by accessor.
- Invalidated outstanding AppRole Secret IDs.
- Verified revoked token rejection with HTTP 403.
- Verified leaked Secret ID rejection with HTTP 400.
- Disabled the analyst object-storage account.
- Verified disabled account access was denied.

## 6. Recovery

- Generated a replacement application credential.
- Rotated OpenBao KV secret to version
  2.
- Synchronized the Kubernetes Secret.
- Restarted the application deployment.
- Verified non-root execution and secret delivery.
- Confirmed application health.
- Confirmed frontend connectivity.
- Confirmed intruder connectivity remained blocked.

## 7. Recovery Troubleshooting

The first connectivity test immediately after
deployment rollout returned connection refused.

A subsequent readiness and connectivity test
succeeded on its first retry.

No network policies were relaxed and no additional
credential rotation was required.

The precise cause of the initial connectivity
failure was not established.

## 8. Preventive Recommendations

1. Use response-wrapped AppRole Secret IDs.
2. Restrict authentication using appropriate CIDRs.
3. Reduce credential lifetime and usage limits.
4. Alert on three permission denials within five minutes.
5. Centralize audit logs in protected storage.
6. Prefer short-lived workload identities.
7. Configure application readiness probes.
8. Regularly exercise credential revocation and recovery.

## 9. Evidence References

- evidence/task7-simulated-access.txt
- ir/findings.json
- evidence/task7-containment.txt
- evidence/task7-rotation-metadata.json
- evidence/task7-recovery.txt
- evidence/task7-recovery-retry.txt
- evidence/task7-recovery-response.json
- evidence/task7-post-recovery-denial.txt

## 10. Limitations

This exercise uses an isolated laboratory environment.
Application secret delivery was verified, but no
actual database authentication was tested.

Raw audit records, passwords, tokens and Secret IDs
are excluded from the public repository.

## 11. Conclusion

The simulated incident was detected and contained.
The application credential was rotated successfully,
application functionality was recovered, and
network isolation remained effective.
