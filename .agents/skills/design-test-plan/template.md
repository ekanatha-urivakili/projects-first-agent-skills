# Test plan

## Test cases
- [TC-1] unit: <fill: rule, with its limits> (trace: LR-1, DC-1)
  Expect: <fill: exact result>
- [TC-2] integration: <fill: parts, and the failure forced> (trace: RR-1, IR-1, DC-2)
  Expect: <fill: exact result, and that the action happened only once>
- [TC-3] e2e: <fill: journey, from the AC line> (trace: US-1)
  Expect: <fill: what the person sees>
- [TC-4] regression: <fill: behaviour that must stay the same> (trace: IM-1)
  Expect: <fill: same result as the baseline>
- [TC-5] performance: <fill: load, data size, environment, duration> (trace: NF-1)
  Expect: <fill: p95, error rate and cost>
- [TC-6] security: <fill: role tries another user's object> (trace: SR-1)
  Expect: <fill: refused, nothing leaked, attempt logged>
- [TC-7] compliance: <fill: control and who checks it> (trace: CR-1)
  Expect: <fill: evidence, where it is kept, for how long>

## Where each test runs
| Test | Automated or manual | Tool or command already in the repository | Test data | Runs on |
|---|---|---|---|---|
| TC-1 | <fill: automated or manual> | <fill: command> | <fill: synthetic fixture> | <fill: every change, nightly or before release> |

## Manual results
Filled in while testing, by the person who did the check.

| Test | Date | Checked by | Result | Evidence |
|---|---|---|---|---|

## Who may do what
| Action | Not signed in | User, own data | User, another's data | Admin | Test |
|---|---|---|---|---|---|
| <fill: action> | <fill: refused> | <fill: allowed> | <fill: refused> | <fill: allowed or refused> | TC-6 |

## OWASP coverage
One row per item of each list in `policies/owasp.md` that applies.
| Item | Applies? | Test, or reason it does not apply |
|---|---|---|
| A01:2025 Broken Access Control | yes | TC-6 |
| <fill: next item> | <fill: yes or no> | <fill: TC id or reason> |

## ISO and compliance evidence
| Topic | Requirement | Test | Evidence and where it is kept | Owner | Gap |
|---|---|---|---|---|---|
| <fill: topic from policies/standards.md> | CR-1 | TC-7 | <fill: record and place> | <fill: owner> | <fill: gap or none> |

## Browsers, devices and older versions
<fill: browsers, screen sizes, assistive technology, old clients and API versions to test>

## Performance baseline
| Measure | Before the change | Target | After the change |
|---|---|---|---|
| <fill: p95, error rate, throughput or cost> | <fill: measured number or not measured> | <fill: NF number> | Filled in at the phase exit |
