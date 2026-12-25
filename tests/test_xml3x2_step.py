import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CT6 = ROOT / "windows/tools/camera_tests/CT6_memory_read_check"
sys.path.insert(0, str(CT6))
import fx3_apply  # noqa: E402
import ct1_common as c  # noqa: E402
import fx3_run  # noqa: E402

DESIGN = ROOT / "contrib/fx3/xml3x2/xml3x2_fx3_v1.json"


class Xml3x2StepFx3(unittest.TestCase):
    def test_libraries_are_present_and_pinned(self):
        for step in ("x36", "x37", "x38"):
            name, sha, _ = fx3_run.WRITE_STEPS[step]
            self.assertEqual(c.sha256((fx3_run.S3 / name).read_bytes()), sha, step)

    def test_forms_and_plan(self):
        self.assertEqual(fx3_apply.STEPS["xml3x2-check"], ("x36",))
        self.assertEqual(fx3_apply.STEPS["xml3x2"], ("x36", "x37"))
        self.assertEqual(fx3_apply.STEPS["xml3x2-putback"], ("x38",))
        self.assertEqual(fx3_apply.one_session_plan(fx3_apply.STEPS["xml3x2"], True), ("x36", "x37"))
        self.assertEqual(fx3_apply.one_session_plan(fx3_apply.STEPS["xml3x2-putback"], False), ("x38",))
        self.assertEqual(fx3_apply.one_session_plan(fx3_apply.STEPS["apply"], True)[0], "check")

    def test_design_does_not_overlap_ogfile_in_libmpr(self):
        d = json.loads(DESIGN.read_text(encoding="utf8"))
        spans = [(int(p["file_off"], 16), len(p["old"]) // 2) for p in d["patches"]]
        designs_dir = ROOT / "windows/tools/modding/designs"
        for f in sorted(designs_dir.glob("ogfile*.json")):
            for p in json.loads(f.read_text(encoding="utf8")).get("patches", []):
                if p.get("binary") == "libmpr.so":
                    a, n = int(p["file_off"], 16), len(p["old"]) // 2
                    self.assertFalse(any(a < s + m and s < a + n for s, m in spans), "%s overlaps at %#x" % (f.name, a))

    def test_launchers_and_kit_options(self):
        for name in ("xml3x2_apply", "xml3x2_putback"):
            self.assertTrue((ROOT / "macos" / (name + ".command")).is_file(), name)
            self.assertTrue((ROOT / "windows" / (name + ".cmd")).is_file(), name)
            self.assertTrue((ROOT / "linux" / (name + ".sh")).is_file(), name)
        ko = json.loads((ROOT / "desktop/kit_options.json").read_text(encoding="utf8"))
        self.assertIn("--xml3x2", ko["extra"])
        action_args = [tuple(a["args"]) for a in ko["actions"]]
        for want in (("xml3x2-check",), ("xml3x2",), ("xml3x2-putback",)):
            self.assertIn(want, action_args)

    def test_source_and_emulation_log_present(self):
        base = ROOT / "contrib/fx3/xml3x2"
        for name in ("build_xml3x2.py", "xml3x2_fx3_v1.json", "emulation_result_xml3x2.txt", "README.md"):
            self.assertTrue((base / name).is_file(), name)

    def test_cli_selftest_and_dry_run(self):
        for argv in (["xml3x2-check", "--dry-run"], ["xml3x2", "--selftest"], ["xml3x2-putback", "--selftest"], ["apply", "--xml3x2", "--dry-run"]):
            r = subprocess.run([sys.executable, "-I", "-B", str(CT6 / "fx3_apply.py")] + argv, capture_output=True, text=True, encoding="utf8", errors="replace")
            self.assertEqual(r.returncode, 0, "%s failed:\n%s\n%s" % (argv, r.stdout, r.stderr))


    def test_unicorn_split_vma_roundtrip(self):
        """Simulate Linux 4.9 splitting libmpr.so into r--p + r-xp VMAs."""
        import os
        import struct
        mpr_env = os.environ.get("FX3_LIBMPR", "")
        if not mpr_env or not Path(mpr_env).is_file():
            self.skipTest("set FX3_LIBMPR to run live Unicorn split-VMA emulation")
        try:
            from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_INTR
            from unicorn import arm64_const as A
        except ImportError:
            self.skipTest("unicorn not installed")
        mpr = Path(mpr_env).read_bytes()
        d = json.loads(DESIGN.read_text(encoding="utf8"))
        load0 = 0x2E192C
        lib_lo = 0x7F00000000
        lib_end = lib_lo + ((load0 + 0xFFF) & ~0xFFF)
        split_maps = (
            f"{lib_lo:x}-{lib_lo + 0x1000:x} r--p 00000000 00:01 100 /usr/lib/libmpr.so\n"
            f"{lib_lo + 0x1000:x}-{lib_lo + 0x6e000:x} r-xp 00001000 00:01 100 /usr/lib/libmpr.so\n"
            f"{lib_lo + 0x6e000:x}-{lib_lo + 0x6f000:x} r-xp 0006e000 00:01 100 /usr/lib/libmpr.so\n"
            f"{lib_lo + 0x6f000:x}-{lib_end:x} r-xp 0006f000 00:01 100 /usr/lib/libmpr.so\n"
            f"{lib_lo + 0x2f2000:x}-{lib_lo + 0x457000:x} rw-p 002e2000 00:01 100 /usr/lib/libmpr.so\n"
        ).encode()

        def run_split(so_path: Path, lib_mem: bytearray):
            elf = so_path.read_bytes()
            X = lambda n: getattr(A, f"UC_ARM64_REG_X{n}")
            sob, stack, stop = 0x10000000, 0x40000000, 0x50000000
            mu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
            mu.reg_write(A.UC_ARM64_REG_CPACR_EL1, mu.reg_read(A.UC_ARM64_REG_CPACR_EL1) | (3 << 20))
            for base, size in ((sob, 0x100000), (stack, 0x100000), (stop, 0x1000)):
                mu.mem_map(base, size)
            e_phoff = struct.unpack_from("<Q", elf, 0x20)[0]
            e_phentsize, e_phnum = struct.unpack_from("<HH", elf, 0x36)
            ph = [struct.unpack_from("<IIQQQQQQ", elf, e_phoff + i * e_phentsize) for i in range(e_phnum)]
            for p in ph:
                if p[0] == 1:
                    mu.mem_write(sob + p[3], elf[p[2]:p[2] + p[5]])
            dyn = next(p for p in ph if p[0] == 2)
            tags = {}
            for o in range(dyn[2], dyn[2] + dyn[5], 16):
                t, v = struct.unpack_from("<qQ", elf, o)
                if t == 0:
                    break
                tags[t] = v
            va2off = lambda va: next(p[2] + va - p[3] for p in ph if p[0] == 1 and p[3] <= va < p[3] + p[5])
            for t, s in ((7, 8), (23, 2)):
                for o in range(va2off(tags[t]), va2off(tags[t]) + tags[s], 24) if t in tags else ():
                    where, info, add = struct.unpack_from("<QQq", elf, o)
                    assert (info & 0xFFFFFFFF) == 1027
                    mu.mem_write(sob + where, struct.pack("<Q", sob + add))
            ctor = struct.unpack("<Q", mu.mem_read(sob + tags[25], 8))[0]
            st = {"out": bytearray(), "writes": [], "fds": {}}

            def svc(uc, _i, _):
                nr = uc.reg_read(X(8))
                a = [uc.reg_read(X(i)) for i in range(6)]
                if nr == 56:
                    raw = uc.mem_read(a[1], 128)
                    path = raw[:raw.index(0)].decode()
                    if path.endswith("readcheck_result.txt"):
                        r = 3
                    elif path == "/proc/self/maps":
                        r = 5
                        st["fds"][5] = [split_maps, 0]
                    elif path == "/proc/self/mem":
                        r = 6
                    elif path.startswith("/proc/"):
                        r = 7
                        st["fds"][7] = [b"im.elf\x00", 0]
                    else:
                        r = -2
                elif nr == 63:
                    if a[0] in st["fds"]:
                        buf, pos = st["fds"][a[0]]
                        chunk = buf[pos:pos + a[2]]
                        if chunk:
                            uc.mem_write(a[1], chunk)
                        st["fds"][a[0]][1] = pos + len(chunk)
                        r = len(chunk)
                    else:
                        r = 0
                elif nr == 64:
                    if a[0] == 3:
                        st["out"].extend(uc.mem_read(a[1], a[2]))
                    r = a[2]
                elif nr == 67:
                    at, n = a[3], a[2]
                    uc.mem_write(a[1], bytes(lib_mem[at - lib_lo:at - lib_lo + n]))
                    r = n
                elif nr == 68:
                    at, n = a[3], a[2]
                    st["writes"].append(at - lib_lo)
                    lib_mem[at - lib_lo:at - lib_lo + n] = bytes(uc.mem_read(a[1], n))
                    r = n
                elif nr in (57, 61, 175):
                    r = 0
                else:
                    raise AssertionError(f"unhandled syscall {nr}")
                uc.reg_write(X(0), r & 0xFFFFFFFFFFFFFFFF)

            mu.mem_write(stop, struct.pack("<I", 0xD503201F))
            mu.hook_add(UC_HOOK_INTR, svc)
            mu.reg_write(A.UC_ARM64_REG_SP, stack + 0x80000)
            mu.reg_write(X(30), stop)
            mu.emu_start(ctor, stop, count=2_000_000)
            return st["out"].decode("utf8", "replace"), st["writes"]

        mem = bytearray(mpr[:load0])
        stock = bytes(mem)
        out, w = run_split(fx3_run.S3 / "libJit_fx3_x36.so", mem)
        self.assertIn("verdict: READY", out)
        self.assertEqual(w, [])
        out, w = run_split(fx3_run.S3 / "libJit_fx3_x37.so", mem)
        self.assertIn("DONE: every site holds the target bytes (apply)", out)
        self.assertTrue(w)
        for p in d["patches"]:
            off = int(p["file_off"], 16)
            nb = bytes.fromhex(p["new"])
            self.assertEqual(bytes(mem[off:off + len(nb)]), nb)
        out, w = run_split(fx3_run.S3 / "libJit_fx3_x38.so", mem)
        self.assertIn("DONE: every site holds the target bytes (put back)", out)
        self.assertEqual(bytes(mem), stock)

if __name__ == "__main__":
    unittest.main()
