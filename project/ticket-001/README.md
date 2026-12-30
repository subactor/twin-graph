# Ticket 001: Package and publish Twin Graph 0.1.0 for offline evidence review

- **ID**: ticket-001
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-30

## Goal and scope

The owner requested creation of subactor/twin-graph and GitHub and PyPI publication using Goal. SESSION_EXECUTION_AUTHORIZATION covers this bounded delivery. Independent validation remains required. Keep Atlas r6.77 unchanged and keep the evaluator offline. The owner selected the Wellmanifest Apache-2.0 profile. Ship to PyPI only after the license text is included.

## Acceptance criteria

- [x] AC-01 The original twelve tests and the example pass, with two PASS, one FAIL and one UNKNOWN and neither authority flag set.
- [x] AC-02 The wheel and source distribution install independently and reproduce the same report.
- [ ] AC-03 GitHub checks cover the package and governance. Publication requires independent review and verification of the released files.

## Local verification

All 20 tests passed. The Python 3.10, 3.12 and 3.14 environments installed the wheel and source distribution separately. Both entry points reproduced the supplied report byte for byte in all six environments.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 72/100 |
| Complexity | L |
| Estimated effort | 110 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->

SESSION_EXECUTION_AUTHORIZATION: explicit new-repository seed request; no product implementation before the real baseline.
