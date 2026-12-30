# Ticket 004: Publish Twin Graph as subactor-twin-graph on PyPI

- **ID**: ticket-004
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-30

## Goal and scope

The owner approved `subactor-twin-graph` for the first PyPI release after the
index declined the original name. SESSION_EXECUTION_AUTHORIZATION on 2026-12-30
covers packaging, documentation, tests, independent review and publication
through Goal. Keep the GitHub repository, evaluation rules, CLI, Python
module, Apache-2.0 license and version 0.1.0 unchanged.

Include the catalog manifest required by the source tests added in
[PR #3](https://github.com/subactor/twin-graph/pull/3). Test the extracted
source distribution independently of the checkout.

## Acceptance criteria

- [x] AC-01 Install `subactor-twin-graph` and verify both `twin-graph` and `python -m twin_graph`.
- [x] AC-02 Verify both distributions, their metadata, the bundled license and the sample graph.
- [ ] AC-03 Confirm independent review, protected integration and the published release on GitHub and PyPI.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 64/100 |
| Complexity | L |
| Estimated effort | 67 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
