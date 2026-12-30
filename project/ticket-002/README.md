# Ticket 002: Include the Wellmanifest Apache 2.0 license in Twin Graph distributions

- **ID**: ticket-002
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-30

## Goal and scope

The owner chose Apache-2.0 under the Wellmanifest public Python package profile. SESSION_EXECUTION_AUTHORIZATION covers the repository license and verification of its inclusion in the GitHub and PyPI distributions.

Use [the canonical template](https://github.com/wellmanifest/license/blob/e430975f093a48c3bfb155a7bbdc34fe5164372d/templates/APACHE_2.0.txt) at SHA-256 `48e3dd3a8d539adb592ab8d6273176aba365d236992abc972385bc5b236f93fa`. Evaluate the distribution after the package change in [PR #1](https://github.com/subactor/twin-graph/pull/1) has reached main.

## Acceptance criteria

- [x] AC-01 Compare the root LICENSE file byte for byte with the approved template.
- [x] AC-02 Verify both Python distributions contain the full text and declare Apache-2.0.
- [ ] AC-03 Require independent review on main and confirm the license on the published artifacts.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 40/100 |
| Complexity | M |
| Estimated effort | 40 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
