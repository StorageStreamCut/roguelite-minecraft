"""Summarize ONE local Gradle invocation. No builds, subprocesses or writes. Python 3.10+."""
import argparse
import collections
import json
from pathlib import Path
import re
import sys
import xml.parsers.expat as expat


def read_log(path):
    markers, games, tasks, signals = [], [], [], []
    lines = large = 0
    game_failure = False
    with path.open("rb") as f:
        bom = f.read(2)
    encoding = "utf-16" if bom in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    with path.open(encoding=encoding, errors="replace") as f:
        while part := f.readline(16384):
            lines += 1
            if len(part) == 16384 and not part.endswith("\n"):
                large += 1
                while part and not part.endswith("\n"):
                    part = f.readline(16384)
                continue  # never interpret a fragment as a complete marker
            line = part.strip()
            if re.fullmatch(r"BUILD (?:SUCCESSFUL|FAILED)(?: in .+)?", line):
                markers = (markers + [line.split()[1]])[-2:]  # two means ambiguous
            if m := re.search(r"(?:^|:\s*)All (\d{1,8}) required tests passed\b", line):
                games = (games + [int(m[1])])[-2:]
            if m := re.fullmatch(r"> Task :test(?: (UP-TO-DATE|FROM-CACHE|SKIPPED|NO-SOURCE|FAILED))?", line):
                tasks = (tasks + [m[1] or "executed"])[-2:]
            if re.search(r"\b[1-9]\d* required tests failed\b", line, re.I):
                game_failure = True
            if len(signals) < 3 and re.search(r"^FAILURE:|^\* What went wrong:|\berror:|\brequired tests failed\b", line, re.I):
                signals.append(lines)  # only line numbers, never arbitrary log text
    return markers, games, tasks, {"log_lines": lines, "oversize_lines": large, "gametest_failure": game_failure, "diagnostic_lines": signals}


def junit(directory):
    fields = ("tests", "failures", "errors", "skipped")
    totals, names, failed = collections.Counter(dict.fromkeys(fields, 0)), set(), []
    for path in sorted(directory.glob("TEST-*.xml")):
        attrs = None
        def start(tag, values):
            nonlocal attrs
            if attrs is None:
                if tag != "testsuite":
                    raise ValueError("unexpected XML root")
                attrs = values
        def forbid_dtd(*_):
            raise ValueError("DTD not allowed")
        parser = expat.ParserCreate()
        parser.StartElementHandler, parser.StartDoctypeDeclHandler = start, forbid_dtd
        with path.open("rb") as f:
            parser.ParseFile(f)  # validates the whole XML, does not build a tree
        name = attrs["name"]
        if name in names:
            raise ValueError("duplicate XML suite")
        names.add(name)
        values = {k: int(attrs[k]) for k in fields}
        if min(values.values()) < 0 or sum(values[k] for k in fields[1:]) > values["tests"]:
            raise ValueError("invalid test counters")
        totals.update(values)
        if values["failures"] + values["errors"] and len(failed) < 3:
            failed.append(name[:120])
    return {"suites": len(names), **totals, "failed_suites": failed}


def summary(log, exit_code, directory=None, expected_junit=None, expected_games=None):
    marks, games, tasks, result = read_log(log)
    issues = []
    result.update(exit_code=exit_code, gradle=marks, test_task=tasks)
    if exit_code or marks != ["SUCCESSFUL"]:
        issues.append("nonzero exit, absent success, or mixed Gradle invocations")
    if directory is not None:
        stats = result["junit"] = junit(directory)
        if len(tasks) != 1 or tasks[0] not in ("executed", "FROM-CACHE", "UP-TO-DATE"):
            issues.append("test task absent, ambiguous, skipped or failed")
        if not stats["tests"] or stats["errors"] or stats["failures"] or stats["skipped"]:
            issues.append("missing tests, failures, errors or skips")
        if expected_junit is not None and stats["tests"] != expected_junit:
            issues.append("unexpected JUnit count")
    if result["gametest_failure"]:
        issues.append("required GameTest failure in log")
    if expected_games is not None:
        result["gametest_required_passed"] = games
        if games != [expected_games]:
            issues.append("missing, duplicate or wrong required GameTest count")
    result["status"] = "CHECK" if issues else "CONSISTENT"
    result["issues"] = issues
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--log", type=Path, required=True)
    cli.add_argument("--exit-code", type=int, required=True)
    cli.add_argument("--junit-dir", type=Path)
    cli.add_argument("--expect-junit", type=int)
    cli.add_argument("--expect-games", type=int)
    a = cli.parse_args()
    if (a.expect_junit is not None and a.junit_dir is None) or any(
        n is not None and n < 1 for n in (a.expect_junit, a.expect_games)
    ):
        cli.error("expected counts must be positive; --expect-junit needs --junit-dir")
    try:
        result = summary(a.log, a.exit_code, a.junit_dir, a.expect_junit, a.expect_games)
    except (OSError, KeyError, ValueError, expat.ExpatError) as error:
        print(json.dumps({"status": "UNREADABLE", "error_type": type(error).__name__}))
        return 2
    print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
    return int(result["status"] != "CONSISTENT")


if __name__ == "__main__":
    sys.exit(main())
