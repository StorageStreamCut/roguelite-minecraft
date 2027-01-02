import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

TOOL = Path(__file__).with_name("qa_brief.py")
spec = importlib.util.spec_from_file_location("qa_brief", TOOL)
brief = importlib.util.module_from_spec(spec)
spec.loader.exec_module(brief)


class SummaryTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.log = self.root / "console.txt"
        self.xml = self.root / "TEST-One.xml"
        self.log.write_text("> Task :test\nBUILD SUCCESSFUL in 1s\n", encoding="utf-8")
        self.xml.write_text('<testsuite name="One" tests="1" failures="0" errors="0" skipped="0"><testcase name="a"/></testsuite>', encoding="utf-8")

    def get(self, code=0, j=1, g=None):
        return brief.summary(self.log, code, self.root, j, g)

    def test_exact_xml_and_task(self):
        x = self.get()
        self.assertEqual((x["status"], x["junit"]["tests"], x["test_task"]), ("CONSISTENT", 1, ["executed"]))

    def test_failed_mixed_and_truncated_builds(self):
        for log in ["BUILD FAILED in 3s", "BUILD SUCCESSFUL\nBUILD SUCCESSFUL", "BUILD SUCCESSFUL\nBUILD FAILED", ""]:
            self.log.write_text("> Task :test\n" + log, encoding="utf-8")
            self.assertEqual(self.get()["status"], "CHECK")

    def test_authoritative_exit(self):
        self.assertEqual(self.get(1)["status"], "CHECK")

    def test_xml_without_task_not_accepted(self):
        for task in ("", "> Task :test NO-SOURCE", "> Task :test SKIPPED"):
            self.log.write_text(task + "\nBUILD SUCCESSFUL\n", encoding="utf-8")
            self.assertEqual(self.get()["status"], "CHECK")

    def test_missing_xml_or_wrong_total(self):
        self.assertEqual(self.get(j=2)["status"], "CHECK")
        self.xml.unlink()
        self.assertEqual(self.get()["status"], "CHECK")

    def test_failure_and_skip(self):
        xml = self.xml.read_text()
        for attr in ("skipped", "errors", "failures"):
            self.xml.write_text(xml.replace(attr+'="0"',attr+'="1"'))
            self.assertEqual(self.get()["status"], "CHECK")

    def test_utf16_cache_and_games(self):
        self.log.write_text("> Task :test FROM-CACHE\n[Server/GameTest]: All 48 required tests passed :)\nBUILD SUCCESSFUL\n", encoding="utf-16")
        x = self.get(g=48)
        self.assertEqual((x["status"], x["test_task"]), ("CONSISTENT", ["FROM-CACHE"]))
        self.assertEqual(self.get(g=49)["status"], "CHECK")
        self.log.write_text("1 required tests failed\n"+self.log.read_text(encoding="utf-16"), encoding="utf-16")
        self.assertEqual(self.get(g=48)["status"], "CHECK")

    def test_duplicate_suite_rejected(self):
        (self.root/"TEST-Dupe.xml").write_bytes(self.xml.read_bytes())
        with self.assertRaises(ValueError):
            self.get()

    def test_untrusted_or_truncated_xml_cli(self):
        for content in [b"<!DOCTYPE testsuite><testsuite/>", self.xml.read_bytes()[:-2]]:
            self.xml.write_bytes(content)
            r = subprocess.run([sys.executable, str(TOOL), "--log", str(self.log), "--exit-code","0","--junit-dir", str(self.root)],capture_output=True,check=False)
            self.assertEqual((r.returncode, json.loads(r.stdout)["status"]), (2, "UNREADABLE"))

    def test_no_bulk_log_or_secret_in_output(self):
        self.log.write_text("x"*100000+"\n"+("private-player-address: error: token\n"*500)+self.log.read_text())
        result = self.get()
        self.assertEqual(result["oversize_lines"], 1)
        self.assertEqual(result["diagnostic_lines"],[2,3,4])
        self.assertLess(len(json.dumps(result)), 512)
        self.assertNotIn("private-player-address",json.dumps(result))


if __name__ == "__main__":
    unittest.main()
