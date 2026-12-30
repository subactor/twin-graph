"""Review a dependency graph against one local evidence snapshot."""

import argparse
import hashlib
import json
import pathlib

from . import __version__

ALLOWED = {"PASS", "FAIL", "UNKNOWN"}
MAX_INPUT_BYTES = 2_000_000


def read(path):
    with pathlib.Path(path).open("rb") as stream:
        raw = stream.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        raise ValueError("input too large")

    def pairs(xs):
        d = {}
        for k, v in xs:
            if k in d:
                raise ValueError("duplicate key")
            d[k] = v
        return d

    return json.loads(raw, object_pairs_hook=pairs), hashlib.sha256(raw).hexdigest()


def evaluate(graph, snapshot):
    if snapshot.get("graph_id") != graph.get("graph_id") or snapshot.get(
        "revision"
    ) != graph.get("revision"):
        raise ValueError("graph identity mismatch")
    if not graph.get("graph_id") or not graph.get("revision"):
        raise ValueError("missing graph identity")
    rows = graph["nodes"]
    if not isinstance(rows, list) or not 1 <= len(rows) <= 256:
        raise ValueError("invalid graph size")
    nodes = {}
    for n in rows:
        k = n["id"]
        if not isinstance(k, str) or not k or k in nodes:
            raise ValueError("invalid or duplicate node")
        if set(n) != {"id", "label", "depends_on", "evidence_keys"}:
            raise ValueError("unknown node field")
        if not all(isinstance(n[key], list) for key in ("depends_on", "evidence_keys")):
            raise ValueError("expected lists")
        if not n["evidence_keys"] or len(set(n["evidence_keys"])) != len(
            n["evidence_keys"]
        ):
            raise ValueError("evidence keys required")
        nodes[k] = n
    for n in nodes.values():
        if len(set(n["depends_on"])) != len(n["depends_on"]) or any(
            d not in nodes for d in n["depends_on"]
        ):
            raise ValueError("unknown or duplicate dependency")
    evidence = snapshot["evidence"]
    if not isinstance(evidence, dict) or any(
        v not in ALLOWED for v in evidence.values()
    ):
        raise ValueError("unknown evidence state")
    states = {}
    visiting = set()

    def visit(k):
        if k in states:
            return states[k]["assessment"]
        if k in visiting:
            raise ValueError("cyclic dependency")
        visiting.add(k)
        node = nodes[k]
        deps = {d: visit(d) for d in node["depends_on"]}
        ev = {e: evidence.get(e, "UNKNOWN") for e in node["evidence_keys"]}
        inputs = list(deps.values()) + list(ev.values())
        assessment = (
            "FAIL" if "FAIL" in inputs else "UNKNOWN" if "UNKNOWN" in inputs else "PASS"
        )
        states[k] = {
            "label": node["label"],
            "assessment": assessment,
            "dependencies": deps,
            "evidence": ev,
        }
        visiting.remove(k)
        return assessment

    for k in sorted(nodes):
        visit(k)
    return {
        "schema": "twin-graph.read-only-assessment/v1",
        "graph_id": graph["graph_id"],
        "revision": graph["revision"],
        "snapshot_id": snapshot.get("snapshot_id"),
        "nodes": states,
        "counts": {
            k: sum(n["assessment"] == k for n in states.values())
            for k in sorted(ALLOWED)
        },
        "authority": "observation_only_no_execution_grant",
        "grants_execution_authority": False,
        "acceptance_granted": False,
        "note": "Assessment of supplied observations, not proof or a grant. No scheduler, routing, execution, or system mutation.",
    }


class ShowVersion(argparse.Action):
    """Inspect package metadata only when explicitly requested."""

    def __call__(self, parser, namespace, values, option_string=None):
        from importlib.metadata import PackageNotFoundError, version

        try:
            installed = version("subactor-twin-graph")
        except PackageNotFoundError:
            installed = "unavailable"

        root = pathlib.Path(__file__).resolve().parents[1]
        latest = None
        if (root / "pyproject.toml").is_file():
            artifacts = (
                path
                for path in (root / "dist").glob("subactor_twin_graph-*")
                if path.name.endswith((".whl", ".tar.gz")) and path.is_file()
            )
            latest = max(
                artifacts, key=lambda path: path.stat().st_mtime_ns, default=None
            )
        print(f"twin-graph {__version__} (source)")
        print(f"Installed metadata: {installed}")
        print(f"Latest local build: {latest.name if latest else 'unavailable'}")
        parser.exit()


def main():
    parser = argparse.ArgumentParser(
        description="Review supplied graph evidence offline"
    )
    parser.add_argument(
        "--version",
        action=ShowVersion,
        nargs=0,
        help="show source, installed and build versions",
    )
    parser.add_argument("graph", help="graph definition in JSON")
    parser.add_argument("snapshot", help="evidence snapshot in JSON")
    args = parser.parse_args()
    graph, graph_hash = read(args.graph)
    snapshot, snapshot_hash = read(args.snapshot)
    report = evaluate(graph, snapshot)
    report.update(graph_sha256=graph_hash, snapshot_sha256=snapshot_hash)
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
