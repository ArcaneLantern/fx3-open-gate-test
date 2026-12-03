import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "windows/tools/camera_tests/CT6_memory_read_check"))
import fx3_apply  # noqa: E402
import ct1_common as c  # noqa: E402
import fx3_run  # noqa: E402

DESIGN = ROOT / "windows/tools/modding/designs/cardspeed_off_fx3_v1.json"
CONTRIB_DESIGN = ROOT / "contrib/fx3/cardspeed/cardspeed_off_fx3_v1.json"


class CardSpeedFx3Tests(unittest.TestCase):
    def test_libraries_are_present_and_pinned(self):
        for step in ("F18", "F19", "F20"):
            name, sha, _ = fx3_run.WRITE_STEPS[step]
            self.assertEqual(c.sha256((fx3_run.S3 / name).read_bytes()), sha, step)
            self.assertIn(step, fx3_run.LEVELS)

    def test_design_is_two_nops_inside_guard(self):
        d = json.loads(DESIGN.read_text(encoding="utf8"))
        self.assertEqual(d, json.loads(CONTRIB_DESIGN.read_text(encoding="utf8")))
        self.assertEqual(d["design"], "cardspeed_off_fx3_v1")
        self.assertEqual(d["build"], "fx3_702")
        g = int(d["guard"]["va"], 16)
        stock = bytes.fromhex(d["guard"]["stock"])
        self.assertEqual(len(stock), d["guard"]["len"])
        self.assertEqual(len(d["sites"]), 2)
        for s in d["sites"]:
            va = int(s["va"], 16)
            self.assertEqual(s["new"], "1f2003d5")
            self.assertEqual(s["stock"], "600200b9")
            self.assertTrue(g <= va and va + 4 <= g + len(stock))
            self.assertEqual(stock[va - g:va - g + 4].hex(), s["stock"])

    def test_plan_and_verdict_parsing(self):
        self.assertEqual(fx3_apply.STEPS["cardspeed-check"], ("F18",))
        self.assertEqual(fx3_apply.STEPS["cardspeed"], ("F18", "F19"))
        self.assertEqual(fx3_apply.STEPS["cardspeed-putback"], ("F20",))
        self.assertEqual(fx3_apply.one_session_plan(fx3_apply.STEPS["cardspeed"], True), ("F18", "F19"))
        self.assertEqual(fx3_apply.one_session_plan(fx3_apply.STEPS["apply"], True)[0], "check")
        prev = fx3_run.WHICH
        try:
            fx3_run.WHICH = "F18"
            f = fx3_run.write_result(
                b"readcheck 1 level 18\neuid 0\n== level 18 verdict: READY: ok\n== done, bytes written before this line: 50\n"
            )
            self.assertTrue(f["header_ok"] and f["complete"] and f["s3"]["ok"])
            self.assertEqual(f["s3"]["outcome"], "CHECK READY")
        finally:
            fx3_run.WHICH = prev

    def test_launchers_and_desktop_options(self):
        for name in ("cardspeed_apply", "cardspeed_putback"):
            self.assertTrue((ROOT / "macos" / (name + ".command")).is_file())
            self.assertTrue((ROOT / "linux" / (name + ".sh")).is_file())
            self.assertTrue((ROOT / "windows" / (name + ".cmd")).is_file())
        d = json.loads((ROOT / "desktop/kit_options.json").read_text(encoding="utf8"))
        args = [tuple(a["args"]) for a in d["actions"]]
        self.assertIn(("cardspeed",), args)
        self.assertIn(("cardspeed-putback",), args)

    def test_selftest_cardspeed_and_putback(self):
        script = str(ROOT / "windows/tools/camera_tests/CT6_memory_read_check/fx3_apply.py")
        for what in ("cardspeed-check", "cardspeed", "cardspeed-putback"):
            r = subprocess.run([sys.executable, "-I", "-B", script, what, "--selftest"],
                               capture_output=True, text=True, encoding="utf8", errors="replace")
            self.assertEqual(r.returncode, 0, f"{what} failed:\n{r.stdout}\n{r.stderr}")


if __name__ == "__main__":
    unittest.main()
