"""Build the FX3 7.02 (and FX3A 2.02) 4-Axis Anamorphic IBIS Roll Lock design (`ibisroll_fx3_v1`) and its C header.

  python -B windows/tools/modding/fx3/gen_fx3_ibisroll.py [--cpapp PATH]

Clean-room verified against FX3 7.02 cpapp-b.bin (load base 0x108000):
  - 0x0096ee00..0x0096ee60 dispatches Pitch/Yaw optical IBIS (0x00957048) when [0x0116acc0+4] in {1,2,3,5},
    Roll IBIS (0x00969f9c -> b.w 0x0096a65c) when [0x0116acc0+0x10] in {1,2,3,5}, and X/Y (0x0094fa20).
  - 0x0096a65c is the Roll IBIS filter/integrator: at 0x0096a66a it calls 0x00971180 ([0x0116ab88+0x1c]) and
    branches via `beq #0x96a730` (5ed0) at 0x0096a670. Replacing 5ed0 with `nop` (00bf) sends every call through
    the reset path (0x0096a672..0x0096a72c), zeroing 0x01434098 (Roll X), 0x0143409c (Roll angle),
    0x01434096, 0x013918cc..0x013918f4 (Roll filter state), and 0x0147a2a8..0x0147a2aa, then returning
    cleanly via `b.w #0x96af54`.
  - 0x0096b154 (get_roll_xy -> 0x0116acc0+0x1c/0x1e via 0x00971348) reads 0x01434098 (ldrh r2,[r2] at 0x0096b15c)
    and 0x0143409a (ldrh r0,[r0] at 0x0096b168). Patching them to `movs r2,#0` (0022) and `movs r0,#0` (0020)
    guarantees (0, 0) even if 0x0143409a held a residual pre-apply value.
  - 0x0096b16e (get_roll_angle_1) and 0x0096b17c (get_roll_angle_2) both execute `ldrsh.w r0,[r0]` (b0f90000)
    from 0x0143409c. Replacing those with `mov.w r0,#0` (4ff00000) at 0x0096b174 (+2) and 0x0096b184 locks all
    Roll angle consumers to 0 while leaving Pitch/Yaw and X/Y 4-axis stabilization untouched.
  - FX3A 2.02 shares identical code and guards across 0x0096a65c..0x0096b198 (FX3A differs from FX3 7.02 only in
    libmpr.so and 5 build-timestamp bytes on cpapp-b.bin page 0x4a8000).

100% volatile RAM-only (OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE).
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

BASE = 0x108000
EXPECTED_CPAPP_SHA256 = "c90d00d807874a5309dc1b65b203287e83608ceee513cc57b53409333fb6bcba"

ROOT = Path(__file__).resolve().parents[4]
DESIGN_OUT = ROOT / "windows/tools/modding/designs/ibisroll_fx3_v1.json"
HEADER_OUT = ROOT / "windows/tools/camera_tests/CT6_memory_read_check/helper/expected_words_ibisroll_fx3_v1.h"

SITES_SPEC = [
    (0x0096A670, "5ed044f2", "00bf44f2",
     "0x0096a670: beq #0x96a730 (5ed0) -> nop (00bf); force Roll IBIS filter to run its reset block"),
    (0x0096B15C, "12880280", "00220280",
     "0x0096b15c: ldrh r2,[r2] (1288) -> movs r2,#0 (0022) in get_roll_xy (0x01434098)"),
    (0x0096B168, "00880880", "00200880",
     "0x0096b168: ldrh r0,[r0] (0088) -> movs r0,#0 (0020) in get_roll_xy (0x0143409a)"),
    (0x0096B174, "4310b0f9", "43104ff0",
     "0x0096b176: ldrsh.w r0,[r0] (b0f90000) -> mov.w r0,#0 (4ff00000) in get_roll_angle_1 (aligned word at 0x0096b174)"),
    (0x0096B184, "b0f90000", "4ff00000",
     "0x0096b184: ldrsh.w r0,[r0] (b0f90000) -> mov.w r0,#0 (4ff00000) in get_roll_angle_2 (0x0143409c)"),
]

GUARDS_SPEC = [
    (0x0096A660, 16, "16-byte prologue guard before 0x0096a670 (push.w/sub/mov/bl 0x971180/cmp r0,#0)"),
    (0x0096A674, 16, "16-byte reset-block guard after 0x0096a670 (zeroes 0x01434098 and 0x013918dc)"),
    (0x0096B14C, 16, "16-byte guard before 0x0096b15c (0x0096b14c..0x0096b15c)"),
    (0x0096B160, 8, "8-byte guard between 0x0096b15c and 0x0096b168 (movw/movt 0x0143409a)"),
    (0x0096B16C, 8, "8-byte guard between 0x0096b168 and 0x0096b174 (bx lr; movw/movt 0x0143409c)"),
    (0x0096B178, 12, "12-byte guard between 0x0096b174 and 0x0096b184 (bx lr; movw/movt 0x0143409c)"),
    (0x0096B188, 16, "16-byte epilogue guard after 0x0096b184 (0x0096b188..0x0096b198)"),
]


def resolve_cpapp(cli_path):
    candidates = []
    if cli_path:
        candidates.append(Path(cli_path))
    elif os.environ.get("FX3_CPAPP_B"):
        candidates.append(Path(os.environ["FX3_CPAPP_B"]))
    elif os.environ.get("FX3_FW_DIR"):
        fw_dir = Path(os.environ["FX3_FW_DIR"])
        candidates.extend([
            fw_dir / "nflasha8/cpapp-b.bin",
            fw_dir / "nflasha8_unpacked/cpapp-b.bin",
        ])
    candidates.extend([
        ROOT / "windows/work/extracted/fx3_702/0700_part_image/dev/nflasha8/cpapp-b.bin",
        ROOT / "windows/work/extracted/fx3_702/0700_part_image/dev/nflasha8_unpacked/cpapp-b.bin",
    ])
    for cand in candidates:
        if cand.is_file():
            data = cand.read_bytes()
            sha = hashlib.sha256(data).hexdigest()
            if sha != EXPECTED_CPAPP_SHA256:
                raise SystemExit(f"cpapp-b.bin sha256 mismatch at {cand}: got {sha}, expected {EXPECTED_CPAPP_SHA256}")
            return data
    raise SystemExit("FX3 7.02 cpapp-b.bin not found; pass --cpapp or set FX3_CPAPP_B / FX3_FW_DIR")


def build_design(cpapp):
    sites = []
    for addr, old_hex, new_hex, what in SITES_SPEC:
        old = bytes.fromhex(old_hex)
        new = bytes.fromhex(new_hex)
        assert addr % 4 == 0 and (addr & 63) <= 60
        assert len(old) == len(new) == 4 and old != new
        actual = cpapp[addr - BASE:addr - BASE + 4]
        assert actual == old, f"{addr:#x}: cpapp has {actual.hex()}, expected {old_hex}"
        sites.append({"ram_address": hex(addr), "old": old_hex, "new": new_hex, "what": what})

    guards = []
    for addr, length, what in GUARDS_SPEC:
        assert 0 < length <= 16
        b = cpapp[addr - BASE:addr - BASE + length]
        for s_addr, _, _, _ in SITES_SPEC:
            assert not (addr < s_addr + 4 and s_addr < addr + length), f"guard {addr:#x} overlaps site {s_addr:#x}"
        guards.append({"ram_address": hex(addr), "bytes": b.hex(), "what": what})

    return {
        "design": "ibisroll_fx3_v1",
        "build": "fx3_702",
        "camera": "FX3 firmware 7.02 (and FX3A firmware 2.02)",
        "kind": "ram_words",
        "title": "4-Axis Anamorphic IBIS Roll Lock (disable Roll axis compensation, preserve Pitch/Yaw/X/Y)",
        "artifact_sha256": EXPECTED_CPAPP_SHA256,
        "generated_by": "windows/tools/modding/fx3/gen_fx3_ibisroll.py",
        "status": "OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE",
        "sites": sites,
        "guards": guards,
        "restore": "put back all 5 words to stock (r17 / ibis-roll-lock-putback), or cold boot (battery out for 10 seconds)",
    }


def render_header(design):
    hx = lambda b: ", ".join("0x%02x" % x for x in b)
    sites = [(int(s["ram_address"], 16), bytes.fromhex(s["old"]), bytes.fromhex(s["new"])) for s in design["sites"]]
    guards = [(int(g["ram_address"], 16), bytes.fromhex(g["bytes"])) for g in design["guards"]]
    out = [
        "/* Generated by windows/tools/modding/fx3/gen_fx3_ibisroll.py from modding/designs/ibisroll_fx3_v1.json (FX3 7.02 / FX3A 2.02). Do not edit. */",
        "/* Words of the coprocessor's RAM tables (cpapp-b.bin 7.02): %d site(s), %d guard(s). */" % (len(sites), len(guards)),
        '#define WORDS_DESIGN "ibisroll_fx3_v1"',
        "struct ram_word { u32 address; u8 stock[4]; u8 changed[4]; };",
        "static const struct ram_word ram_words[] = {",
    ]
    out += ["    { 0x%x, { %s }, { %s } }," % (a, hx(o), hx(n)) for a, o, n in sites]
    out += [
        "};",
        "/* bytes beside the sites that must be as listed before anything is written */",
        "struct ram_guard { u32 address; u32 len; u8 bytes[16]; };",
        "static const struct ram_guard ram_guards[] = {",
    ]
    out += ["    { 0x%x, %d, { %s } }," % (a, len(b), hx(b + b"\0" * (16 - len(b)))) for a, b in guards]
    out += ["};"]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpapp", help="path to unpacked FX3 7.02 cpapp-b.bin")
    args = ap.parse_args()
    cpapp = resolve_cpapp(args.cpapp)
    design = build_design(cpapp)
    DESIGN_OUT.write_bytes((json.dumps(design, indent=1) + "\n").encode("utf8"))
    HEADER_OUT.write_bytes(render_header(design).encode("utf8"))
    print(f"Wrote {DESIGN_OUT.relative_to(ROOT)} and {HEADER_OUT.relative_to(ROOT)} ({len(design['sites'])} sites, {len(design['guards'])} guards)")


if __name__ == "__main__":
    main()
