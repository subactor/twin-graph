# Twin Graph

Twin Graph reviews a dependency graph against a snapshot of supplied evidence. It reports **PASS**, **FAIL** or **UNKNOWN** for each node and shows the direct dependencies and evidence behind the result.

The evaluator works offline. A PASS describes the supplied observations. It grants no permission, accepts no work and starts no tasks.

## Install

Python 3.10 or later is required. The evaluator uses only the Python standard library.

The PyPI package `subactor-twin-graph` provides the `twin-graph` command and the `twin_graph` Python module.

```sh
python -m pip install subactor-twin-graph
twin-graph --version
twin-graph --help
```

## Try the four-node example

From a source checkout, run either command with the [graph](https://github.com/subactor/twin-graph/blob/main/examples/graph.json) and [snapshot](https://github.com/subactor/twin-graph/blob/main/examples/snapshot.json) for a fictional editorial catalogue.

```sh
twin-graph examples/graph.json examples/snapshot.json
python -m twin_graph examples/graph.json examples/snapshot.json
```

Both commands write the same [JSON report](https://github.com/subactor/twin-graph/blob/main/examples/report.json) to standard output.

| Node | Assessment | Reason |
| --- | --- | --- |
| `draft` | PASS | The snapshot records that a draft exists. |
| `quality` | PASS | The draft passed, and both copy and images passed review. |
| `print` | FAIL | The print proof failed. |
| `web` | UNKNOWN | The snapshot contains no web proof. |

The print and web options both depend on quality. Neither depends on the other. Adding `"web_proof": "PASS"` to the snapshot's `evidence` object changes only the web result. Run the review again after changing the snapshot.

## Inputs and assessment

Supply two JSON files, each at most 2,000,000 bytes. Duplicate object keys are rejected.

- The graph contains `graph_id`, `revision` and 1 to 256 nodes. Each node has a unique string `id`, a `label`, a `depends_on` list of node IDs and a nonempty `evidence_keys` list. Dependencies must exist and form an acyclic graph.
- The snapshot has matching `graph_id` and `revision` values, an optional `snapshot_id` and an `evidence` object mapping keys to `PASS`, `FAIL` or `UNKNOWN`.

Each node combines its dependencies and required evidence. Any FAIL takes precedence. Otherwise, a missing key or an explicit UNKNOWN yields UNKNOWN. A node passes only when every input passes.

The report includes the SHA-256 digest of each input file, the per-node assessments and totals. The fields `grants_execution_authority` and `acceptance_granted` are always false. A completed review can contain failed nodes. Read the report for the outcome.

## Scope of the prototype

[URIProcess](https://github.com/wellmanifest/uriprocess) covers process packaging and provenance. [Taskand](https://github.com/wellmanifest/taskand) defines execution. Policy DSL and Wellman own rule validation. Twin Bench measures quality and Twin Owner interprets results.

Native integrations remain untested. The prototype does not collect evidence, authenticate its source, contact services, schedule work or modify repositories. URI Bus and Planfile adapters are future work.

## Test from source

```sh
python -m unittest discover -s tests -v
```

## Further work

- Compare the graph schema with URI2Flow and URIProcess before extending it.
- Qualify read-only evidence adapters and verify provenance independently.
- Compare historical assessments with independent reviewer labels in Twin Bench.
- Show assessment history to the owner while preserving the boundary between observation and authorization.

## License

[Apache License 2.0](https://www.apache.org/licenses/LICENSE-2.0) (`Apache-2.0`).
