"""Regression tests for the shipped example, report and input reader."""

import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from twin_graph.__main__ import evaluate, main, read

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
GRAPH = EXAMPLES / "graph.json"
SNAPSHOT = EXAMPLES / "snapshot.json"


class ReviewCLI(unittest.TestCase):
    def test_version_needs_no_graph_or_snapshot(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "twin_graph", "--version"],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
        )
        version = (ROOT / "VERSION").read_text().strip()
        self.assertIn(f"twin-graph {version} (source)", result.stdout)
        self.assertIn("Installed metadata:", result.stdout)
        self.assertIn("Latest local build:", result.stdout)

    def test_version_looks_up_the_pypi_distribution(self):
        output = io.StringIO()
        with (
            patch("importlib.metadata.version", return_value="1.2.3") as lookup,
            patch.object(sys, "argv", ["twin-graph", "--version"]),
            redirect_stdout(output),
            self.assertRaises(SystemExit) as exit_info,
        ):
            main()
        self.assertEqual(exit_info.exception.code, 0)
        lookup.assert_called_once_with("subactor-twin-graph")
        self.assertIn("Installed metadata: 1.2.3", output.getvalue().splitlines())

    def test_module_reproduces_reference_report_and_input_digests(self):
        result = subprocess.run(
            [sys.executable, "-B", "-m", "twin_graph", str(GRAPH), str(SNAPSHOT)],
            cwd=ROOT,
            capture_output=True,
            check=True,
            text=True,
        )
        self.assertEqual(result.stderr, "")
        report = json.loads(result.stdout)
        self.assertEqual(report, json.loads((EXAMPLES / "report.json").read_bytes()))
        for path, key in [(GRAPH, "graph_sha256"), (SNAPSHOT, "snapshot_sha256")]:
            self.assertEqual(report[key], hashlib.sha256(path.read_bytes()).hexdigest())

    def test_missing_and_explicit_unknown_produce_the_same_assessment(self):
        graph, _ = read(GRAPH)
        snapshot, _ = read(SNAPSHOT)
        missing = evaluate(graph, snapshot)
        snapshot["evidence"]["web_proof"] = "UNKNOWN"
        self.assertEqual(missing, evaluate(graph, snapshot))

    def test_alternative_branches_use_separate_evidence(self):
        graph, _ = read(GRAPH)
        snapshot, _ = read(SNAPSHOT)
        snapshot["evidence"]["web_proof"] = "PASS"
        report = evaluate(graph, snapshot)
        self.assertEqual(report["nodes"]["web"]["assessment"], "PASS")
        self.assertEqual(report["nodes"]["print"]["assessment"], "FAIL")

    def test_unknown_dependency_and_failed_evidence(self):
        graph, _ = read(GRAPH)
        snapshot, _ = read(SNAPSHOT)
        del snapshot["evidence"]["images_reviewed"]
        snapshot["evidence"]["web_proof"] = "PASS"
        report = evaluate(graph, snapshot)
        self.assertEqual(report["nodes"]["quality"]["assessment"], "UNKNOWN")
        self.assertEqual(report["nodes"]["web"]["assessment"], "UNKNOWN")
        self.assertEqual(report["nodes"]["print"]["assessment"], "FAIL")

    def test_even_all_pass_does_not_grant_authority(self):
        graph, _ = read(GRAPH)
        snapshot, _ = read(SNAPSHOT)
        snapshot["evidence"].update(web_proof="PASS", print_proof="PASS")
        report = evaluate(graph, snapshot)
        self.assertEqual(report["counts"], {"PASS": 4, "FAIL": 0, "UNKNOWN": 0})
        self.assertIs(report["acceptance_granted"], False)
        self.assertIs(report["grants_execution_authority"], False)

    def test_read_rejects_duplicate_evidence_keys(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "snapshot.json"
            path.write_bytes(b'{"evidence":{"proof":"FAIL","proof":"PASS"}}')
            with self.assertRaisesRegex(ValueError, "duplicate key"):
                read(path)

    def test_read_enforces_byte_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "graph.json"
            path.write_bytes(b"{}" + b" " * 1_999_998)
            self.assertEqual(read(path)[0], {})
            with path.open("ab") as stream:
                stream.write(b" ")
            with self.assertRaisesRegex(ValueError, "input too large"):
                read(path)
