"""CI runs the suite in parts side by side; together the parts must run every test once."""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from conftest import SLOW_FILE_SECONDS, split_files  # noqa: E402

FILES = {
    "test_alpha.py": "def test_a1(): pass\ndef test_a2(): pass\n",
    "test_beta.py": "import pytest\n@pytest.mark.parametrize('n', range(3))\ndef test_b(n): pass\n",
    "test_gamma.py": "def test_g1(): pass\n",
    "test_delta.py": "class TestD:\n    def test_d1(self): pass\n    def test_d2(self): pass\n",
}


def _passed(result) -> set[str]:
    return set(re.findall(r"^(\S+::\S+) PASSED", result.stdout.str(), re.MULTILINE))


@pytest.fixture
def suite(pytester, monkeypatch):
    pytester.makeconftest((ROOT / "conftest.py").read_text(encoding="utf-8"))
    pytester.makepyfile(**FILES)
    monkeypatch.setenv("PYTHONPATH", str(ROOT))  # the conftest patches sonyremote.camera
    return pytester


def test_parts_are_disjoint_and_together_run_every_test(suite):
    everything = _passed(suite.runpytest_subprocess("-p", "no:cacheprovider", "-v"))
    assert len(everything) == 8
    seen: list[str] = []
    files_seen: list[str] = []
    for index in range(3):
        result = suite.runpytest_subprocess("-p", "no:cacheprovider", "-v", f"--test-part={index}/3")
        part = _passed(result)
        assert part, f"part {index} ran nothing"
        seen.extend(part)
        files_seen.extend({test.split("::")[0] for test in part})
    assert sorted(seen) == sorted(everything)
    assert len(files_seen) == len(set(files_seen)) == len(FILES)  # a file stays whole in one part


@pytest.mark.parametrize("spec", ["3/3", "1", "a/3", "-1/3", "0/0"])
def test_a_malformed_part_is_a_usage_error_not_a_silent_skip(suite, spec):
    result = suite.runpytest_subprocess("-p", "no:cacheprovider", f"--test-part={spec}")
    assert result.ret == pytest.ExitCode.USAGE_ERROR
    assert "--test-part" in result.stderr.str()


def test_split_puts_the_slowest_files_in_different_parts_and_covers_every_file():
    counts = {path: 1 for path in SLOW_FILE_SECONDS} | {f"tests/test_new_{n}.py": 10 for n in range(40)}
    for parts in (2, 3, 4):
        assignment = split_files(counts, parts)
        assert assignment.keys() == counts.keys()
        assert set(assignment.values()) == set(range(parts))
        slowest = sorted(SLOW_FILE_SECONDS, key=SLOW_FILE_SECONDS.get, reverse=True)[:parts]
        assert len({assignment[path] for path in slowest}) == parts
        assert split_files(dict(reversed(counts.items())), parts) == assignment  # order-free


def test_ci_takes_each_part_from_the_matrix_so_none_is_left_out():
    """job-index runs 0..total-1; a hand-written index list could skip a part unnoticed."""
    ci = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    run = 'bash scripts/test_safe.sh "--test-part=${{ strategy.job-index }}/${{ strategy.job-total }}"'
    assert ci.count(run) == 1
    assert ci.count("bash scripts/test_safe.sh") == 1  # no unsplit or second copy of the gate
    assert "needs: test-safe-part" in ci and 'test "$RESULT" = success' in ci
