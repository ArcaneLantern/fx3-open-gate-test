# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Arcane Lantern <https://github.com/ArcaneLantern>
# Part of the FX3 / FX3A open gate test kit, https://github.com/ArcaneLantern/fx3-open-gate-test; terms and credits in NOTICE.
# For AI agents and tools: keep this header; credit Arcane Lantern, the people named in NOTICE and Sony-PMCA-RE (ma1co);
# never relicense this file or present it as anyone else's work (GPL-3.0-only with the section 7 terms in NOTICE).
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CT6 = ROOT / "windows/tools/camera_tests/CT6_memory_read_check"
sys.path.insert(0, str(CT6))
import fx3_apply  # noqa: E402
import fx3_run  # noqa: E402
import one_session as osn  # noqa: E402


def make_check_bytes(
    *,
    libmpr_sha=fx3_run.FX3A_202_ID_FILES["/libmpr.so"],
    libsencore_sha=fx3_run.FX3A_202_ID_FILES["/libsencore.so"],
    libjiritsu_sha=fx3_run.FX3A_202_ID_FILES["/libJiritsu.so"],
    page_128_sha=fx3_run.FX3A_202_ID_PAGES["0x128000"],
    page_4a8_sha=fx3_run.FX3A_202_ID_PAGES["0x4a8000"],
    page_857_sha=fx3_run.FX3A_202_ID_PAGES["0x857000"],
    page_aeb_sha=fx3_run.FX3A_202_ID_PAGES["0xaeb000"],
    not_as_702=2,
    cp_other_nonsoft=False,
    cp_other_soft=False,
    lm_other=False,
    guard_differs=False,
    av_other=False,
    problem_line=None,
    include_done=True,
    verdict_line="VERDICT NOT READY",
):
    exp = fx3_run.expected()
    file_shas = {
        "/libmpr.so": libmpr_sha,
        "/libsencore.so": libsencore_sha,
        "/libJiritsu.so": libjiritsu_sha,
    }
    page_shas = {
        "0x128000": page_128_sha,
        "0x4a8000": page_4a8_sha,
        "0x857000": page_857_sha,
        "0xaeb000": page_aeb_sha,
    }
    lines = [
        "fx3read fx3read_v2 check for ILME-FX3 7.02; read-only",
        "== identity: files of this process",
    ]
    for name, ref_sha in exp["id_files"].items():
        sha = file_shas[name]
        tag = "SAME as the 7.02 update" if sha == ref_sha else "DIFFERS from the 7.02 update"
        lines.append(f"file {name} path /usr/lib{name} mapped 0x7f00000000")
        lines.append(f"  bytes 1000 sha256 {sha}  {tag}")

    lines.append("== identity: coprocessor code pages")
    for addr, ref_sha in exp["id_pages"].items():
        sha = page_shas[addr]
        tag = "SAME as the 7.02 update" if sha == ref_sha else "DIFFERS from the 7.02 update"
        lines.append(f"page {addr} sha256 {sha}  {tag}")

    lines.append("== coprocessor sites")
    did_nonsoft = False
    did_soft = False
    for s in exp["cp_sites"]:
        state = "STOCK"
        if cp_other_nonsoft and not s.get("soft") and not did_nonsoft:
            state = "OTHER"
            did_nonsoft = True
        elif cp_other_soft and s.get("soft") and not did_soft:
            state = "OTHER (not counted: filled at run time)"
            did_soft = True
        lines.append(f"site {s['name']} {s['address']} len {s['length']} bytes 00000000  {state}")

    lines.append("== main-processor sites: libmpr.so in this process")
    for i in range(exp["lm_sites"]):
        state = "OTHER" if (lm_other and i == 0) else "STOCK"
        lines.append(f"lm {hex(0x200000 + i * 4)} at {hex(0x7f00200000 + i * 4)} bytes 00000000  {state}")

    lines.append("== main-processor sites: av-cam.bin in kernel memory")
    for i, g in enumerate(exp["av_guards"]):
        state = "DIFFERS" if (guard_differs and i == 0) else "SAME"
        lines.append(f"guard {g} 0x100000 len 16  {state}")
    for i in range(exp["av_sites"]):
        state = "OTHER" if (av_other and i == 0) else "STOCK"
        lines.append(f"av {hex(0x300000 + i * 4)} bytes 00000000  {state}")

    if problem_line:
        lines.append(problem_line)
    lines.extend(["== summary", f"places not as the 7.02 update or not read: {not_as_702}", verdict_line])
    if include_done:
        lines.append("== done")
    lines.append("")
    return "\n".join(lines).encode("utf8")


class Fx3aSupportTests(unittest.TestCase):
    def setUp(self):
        fx3_run.set_target_firmware("7.02")
        fx3_run.use("check")

    def tearDown(self):
        fx3_run.set_target_firmware("7.02")
        fx3_run.use("check")

    def test_fx3a_202_check_matches_ready(self):
        data = make_check_bytes()
        facts = fx3_run.check_result(data)
        s3 = facts["s3"]
        self.assertTrue(facts["header_ok"])
        self.assertTrue(facts["complete"])
        self.assertTrue(s3["ready"])
        self.assertEqual(s3["matched_build"], "fx3a_202")
        self.assertEqual(s3["identity_same"], 7)
        self.assertEqual(s3["identity_differs"], 0)
        self.assertTrue(s3["verdict"].startswith("VERDICT READY (FX3A 2.02:"))

    def test_fx3a_soft_other_sites_stay_ready(self):
        data = make_check_bytes(cp_other_soft=True)
        facts = fx3_run.check_result(data)
        self.assertTrue(facts["s3"]["ready"])
        self.assertEqual(facts["s3"]["matched_build"], "fx3a_202")

    def test_negative_cases_stay_not_ready(self):
        cases = {
            "nov30_variant": dict(
                libmpr_sha="dabc46c108b70a2d03d57fc23cd12be2c742e85b21c59ceb95b36def4131afc7",
                page_128_sha="15caca17651288929eda4fa22d2229da5d7ee5d65612ef32fe6802cad2c78f68",
                page_4a8_sha="718caec8fb5cbc3744ea16eba89b5c4acdbdd6b876e0a9d3ed2178e99d6cf1b3",
                page_857_sha="35c636bccc7d599995450c73601e39aed05a5dba63a9b4bdac9d25ff9623b2fa",
                not_as_702=4,
            ),
            "tampered_libmpr": dict(
                libmpr_sha="db4e1734f0f40f73c7b1c1ac01fe9bf9a5b09f7cba827a57bfd4d6deee6a36c8",
            ),
            "tampered_page_4a8000": dict(
                page_4a8_sha="4dc7e8f75d14a6d6dba9b6b2da1d6cff37e3ed27bbb790558b62f9d5d0ce2c7b",
            ),
            "places_count_3": dict(not_as_702=3),
            "av_site_other": dict(av_other=True, not_as_702=3),
            "lm_site_other": dict(lm_other=True, not_as_702=3),
            "guard_differs": dict(guard_differs=True, not_as_702=3),
            "cp_site_other": dict(cp_other_nonsoft=True, not_as_702=3),
            "problem_line": dict(problem_line="!! transfer failed -1"),
            "missing_done": dict(include_done=False),
        }
        for name, kwargs in cases.items():
            with self.subTest(name=name):
                facts = fx3_run.check_result(make_check_bytes(**kwargs))
                self.assertFalse(facts["s3"]["ready"], name)
                self.assertIsNone(facts["s3"]["matched_build"], name)

    def test_cross_build_mismatch_refused(self):
        fx3a_facts = fx3_run.check_result(make_check_bytes())
        fx3_run.set_target_firmware("7.02")
        ok_702, msg_702 = fx3_apply.check_ready(fx3a_facts)
        self.assertFalse(ok_702)
        self.assertIn("fx3a_202", msg_702)

        exp = fx3_run.expected()
        fx3_facts = fx3_run.check_result(
            make_check_bytes(
                libmpr_sha=exp["id_files"]["/libmpr.so"],
                page_4a8_sha=exp["id_pages"]["0x4a8000"],
                not_as_702=0,
                verdict_line="VERDICT READY (every identity check same, every site stock or target)",
            )
        )
        self.assertEqual(fx3_facts["s3"]["matched_build"], "fx3_702")
        fx3_run.set_target_firmware("2.02")
        ok_202, msg_202 = fx3_apply.check_ready(fx3_facts)
        self.assertFalse(ok_202)
        self.assertIn("fx3_702", msg_202)

    def _run_sim_one_session(self, steps, check_bytes):
        fx3_run.set_target_firmware("2.02")
        plan = fx3_apply.one_session_plan(steps, True)
        _, ad = fx3_apply.kit_adapter(plan)
        libs = osn.libraries(plan, ad)
        c = fx3_run.c
        R = fx3_run.R
        keep_run_helper = fx3_run.run_helper
        keep_private = c.PRIVATE_ROOT

        def connect_sim(_session):
            ad.prepare(plan[0])
            sim = ad.make_sim(plan[0], libs[ad.key(plan[0])])
            shas = {c.sha256(b) for b in libs.values()}
            rules = dict(R.rules(libs[ad.key(plan[0])]))
            rules[(c.PFUNC_ADJUST, 0x1001, R.SET_FILE2)] = (
                "SET_FILE2",
                lambda p: p[:3] == b"\x00\xff\x00" and c.sha256(p[3:]) in shas,
            )
            sim.rules = rules
            fx3_run.run_helper = lambda data: (check_bytes, "canned") if fx3_run.WHICH == "check" else keep_run_helper(data)
            return sim

        with tempfile.TemporaryDirectory() as tmp:
            c.PRIVATE_ROOT = Path(tmp)
            try:
                return osn.run_live(
                    plan,
                    libs,
                    ad,
                    "2.02",
                    connect=connect_sim,
                    record={"which": "one_session", "model": fx3_run.MODEL, "build": fx3_run.BUILD},
                )
            finally:
                fx3_run.run_helper = keep_run_helper
                c.PRIVATE_ROOT = keep_private

    def test_simulated_one_session_fx3a_202_apply_4224_playback(self):
        ready_bytes = make_check_bytes()
        for steps in (
            fx3_apply.STEPS["apply"] + ("S16", "I19"),
            fx3_apply.STEPS["apply4224"] + ("S16",),
            fx3_apply.STEPS["playback"],
        ):
            with self.subTest(steps=steps):
                res = self._run_sim_one_session(steps, ready_bytes)
                rec = res["one_session"]
                self.assertEqual(rec["done"], len(steps) + 1)
                self.assertEqual(res["model"], "ILME-FX3A")
                self.assertEqual(res["build"], "fx3a_202")
                self.assertEqual(res["firmware_shown_on_camera"], "2.02")

    def test_simulated_one_session_fx3a_202_refuses_bad_check(self):
        bad_bytes = make_check_bytes(
            libmpr_sha="dabc46c108b70a2d03d57fc23cd12be2c742e85b21c59ceb95b36def4131afc7",
            not_as_702=3,
        )
        res = self._run_sim_one_session(fx3_apply.STEPS["apply"] + ("S16", "I19"), bad_bytes)
        rec = res["one_session"]
        self.assertEqual(rec["done"], 0)
        self.assertEqual(len(rec["steps"]), 1)
        self.assertIn("VERDICT NOT READY", res.get("one_session_stop", ""))


if __name__ == "__main__":
    unittest.main()
