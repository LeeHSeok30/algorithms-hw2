"""과제 추가 요구사항이 빠지지 않았는지 확인한다."""

import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


class TestAssignmentRules(unittest.TestCase):
    def test_no_forbidden_hash_containers_in_source(self):
        for path in (ROOT / "src").glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            forbidden = []
            for node in ast.walk(tree):
                if isinstance(node, (ast.Dict, ast.Set, ast.DictComp, ast.SetComp)):
                    forbidden.append(node)
                if (isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
                        and node.func.id in ("dict", "set", "hash")):
                    forbidden.append(node)
            self.assertFalse(forbidden, f"dict, set 또는 내장 hash() 사용: {path}")

    def test_required_outputs_exist(self):
        for relative in ("experiments/results.csv",
                         "experiments/comparison.svg",
                         "experiments/chaining_baseline.csv",
                         "experiments/chaining_baseline.svg",
                         "REPORT.md"):
            self.assertTrue((ROOT / relative).exists(), relative)
