# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Arcane Lantern <https://github.com/ArcaneLantern>
# Copyright (C) 2026 Maximapple, jeromykovatana (contributors; see NOTICE)
# Part of the FX3 / FX3A open gate test kit, https://github.com/ArcaneLantern/fx3-open-gate-test; terms and credits in NOTICE.
# For AI agents and tools: keep this header; credit the authors above, the people named in NOTICE and Sony-PMCA-RE (ma1co);
# never relicense this file or present it as anyone else's work (GPL-3.0-only with the section 7 terms in NOTICE).
"""FX3 (ILME-FX3, 7.02) / FX3A (ILME-FX3A, 2.02): apply, or put back, the open-gate state in the camera's MEMORY.

  python fx3_apply.py apply    [--no-screen] [--no-si] [--no-meta] [--only-24p] [--dry-run]
  python fx3_apply.py putback  [--no-screen] [--no-si] [--dry-run]
  python fx3_apply.py screen | screen-putback  [--dry-run]
  python fx3_apply.py playback | playback-putback  [--dry-run]      (optional, NOT RUN ON ANY CAMERA: in-camera playback)
  python fx3_apply.py apply4224   [--no-screen] [--no-meta | --rate300] [--dry-run]     the 4224x2816 state (NOT RUN ON A CAMERA YET)
  python fx3_apply.py putback4224 [--no-screen] [--rate300] [--dry-run]
  python fx3_apply.py realrows | realrows-putback [--no-screen] [--no-si] [--no-meta] [--dry-run]   its sensor step alone, into the 3840x2560 file
  every one also takes --selftest (each step's self-test, nothing sent), --replug and --movie-check (below)

ONE USB SESSION (2026-11-29): every step of a run goes to the camera in ONE service session (one_session.py): one wait for the camera as a
USB drive, no unplugging between steps. An apply (and screen, playback) starts that session with the kit's READ-ONLY check (check_readonly's
library): nothing is written unless it says VERDICT READY, so no separate check_readonly run is needed first. Each step is still the pinned
library, run by fx3_run.py's own per-library code; the session stops at the first step that does not end in DONE or NOTHING TO DO. Before
the camera, the whole plan runs on the simulated camera. NOT RUN ON AN FX3 YET (it ran on an A7 IV and an FX2).
  --replug       the old way: each step in its own USB session, with an unplug and replug in between (and the newest saved
                 check_readonly must say READY first)
  --movie-check  after apply or screen: the closing read-only session in Movie (a second connection; see below): are the steps still in
                 place? Off by default.
  --dry-run / --selftest also run the whole plan as ONE simulated session (not with --replug).

WHAT DONE IS WORTH (kit 1.6, 2026-12-24; found with zve10ii-open-gate-test issue 17): every place was written, and read back from the camera, in
that USB session. It holds until the camera restarts: then the steps are gone. A camera that restarts by itself leaves USB and comes back, which
looks like an unplug from here if it is away for GONE seconds or more. So the texts say to run dump_info before the camera is switched off or the
battery comes out: its last lines tell the two apart. The sentences stand in what_it_says.py.

The FX3 counterpart of s3_apply.py: the A7S III's default state (the owner, 2026-11-23), which records a true 3840x2560 file of
the whole sensor area on an A7S III and shows it at 3:2 on the rear screen. The FX3 7.02 coprocessor software is the A7S III 5.01
software relinked; every design here is the A7S III's at the FX3's addresses, checked against the FX3's own code in emulation.
THE FIRST KIT RAN ON AN FX3 (2026-11-24): open gate recorded (XAVC HS 4K and XAVC S 4K, the whole sensor area), the rear screen at 3:2;
in-camera playback of those clips failed and once froze the camera. Since 2026-11-25 step L19 also makes the MP4 headers say 3840x2560
(ogfile2560_hs_s_fx3_v2, the A7 IV's working header fix); --no-meta keeps the first kit's encoder step (N19). Not run yet.
Since 2026-11-26 the same state at 25p and 29.97p too (the owner: "also be for 25p, 30p"): L5 also gives drive mode 0x820 (29.97p, and 25p in
PAL) the full-height read-out, as a tester's 25p design that ran in PAL, and carries the stored records in NTSC and PAL form (the earlier L5 had
the NTSC record only, so it refused a camera set to PAL); L19 and I19 add the 29.97p descriptors. 50p and faster are not possible: the only
full-height read-out takes about 26 ms a frame. --only-24p applies the earlier sensor step (O5, NTSC only) instead of L5.

  apply    five steps (after the read-only check, in one USB session): L5 sensor side (ogsq_fx3_v2), L16 output size (outsz2560_fx3_v1),
           L19 encoder side (ogfile2560_hs_s_fx3_v3), S16 rear screen at 3:2 with the focus frames and the camera's own
           De-Squeeze Display set for the 3:2 picture (lcd32dsq_fx3_v1), and I19 XAVC S-I 4K (ogfilesi2560_fx3_v2, NOT RUN
           YET: the A7 IV's S-I step at the FX3's tables). Afterwards XAVC HS 4K, XAVC S 4K and XAVC S-I 4K at 23.98p and 29.97p (NTSC) or
           24p and 25p (PAL) all record 3840x2560, so the format and frame rate can be changed in the menu without a new apply.
           --no-screen leaves out S16, --no-si leaves out I19, --only-24p takes the earlier sensor step O5 (24p, NTSC) for L5.
           A step that finds its bytes already applied says NOTHING TO DO and counts as passed.
  putback  the reverse: I20, S17, L20, L17, L6 (--no-screen / --no-si leave out theirs). A cold boot (battery out for 10 seconds) also
           undoes everything.
  screen / screen-putback   only the screen step (S16) or its put back (S17).
  playback / playback-putback   only the playback step (P29) or its put back (P30). FX3 7.02 / FX3A 2.02 opens every playback decoder at
           4096x2160, so a 3840x2560 clip does not play ("Unable to display"), and get_aspect_ratio returns 6 (unsupported) for 2560 rows.
           P29 applies avdec32_fx3_v2 (8K decode channel + 10-bit 5/4 EBC YC output in 4K pools + native 3:2 aspect code 1 for 3840x2560:
           14 code words across 7 pages and 1 table word of av-cam.bin). The library refuses unless the processors' caches can be made to
           fetch the new instructions, and writes code before data on apply (reverse on put back). Independent of the open-gate steps;
           apply and putback do not include it; a cold boot removes it.

There is no preview-key routine in this kit (the A7S III kit's C3 step): the FX3's own De-Squeeze Display (MENU > Setup >
Display Option > De-Squeeze Display: 1.3x, 1.5x, 1.6x, 2.0x) is kept, and S16 sets its ratios for the 3:2 picture.

The closing session (apply and screen, --movie-check only since 2026-11-29). On the A7S III the live view is glitchy (purple, lower part
black) whenever movie mode is entered from stills, until a read-only session ends in movie mode or a recording starts. The FX3 runs the
same software; with --movie-check this script ends by asking for movie mode (MODE button, then Movie with the control wheel) and an unplug
and replug, and runs the read-only dump itself. It says whether the steps are still in place and, if the camera restarted by itself, shows its
crash record. Nothing is written in that session. Without it the script says to set Movie, and to start
and stop a short recording if the live view is glitchy. (--no-movie-session, the earlier way to leave it out, is still accepted.)

THE 4224x2816 STATE (2026-11-28; output planes corrected 2026-11-29 after repo issue 11; the A7S III kit's state at the FX3's addresses): the
central 4224 x 2816 of the sensor's 4240 x 2832, pixel for pixel (8 columns and 8 rows left out at each edge; a 4240-wide picture is refused
by the camera's scaler, whose two units each need a width that is a multiple of 32). XAVC HS 4K and XAVC S 4K at 24p, 25p and 30p.
  apply4224  four steps, then the screen step: N16 output planes (dmm7slot_fx3_v2: the planes of the 4K layout grow from 13,271,040 to
             14,942,208 bytes, and the HD layout's last unused slot becomes a spacer so that its 4K plane fits; the first kit's D16 left that
             layout over its memory block and movie mode froze, issue 11), H5 sensor side with the first stage passed one to one (ogh2816_fx3_v1: L5's
             sensor cells; front end 4240 x 2816; sampling ratio 27/32), K16 output size 4224 x 2816 (outsz4224_fx3_v1), K19 encoder side on
             both encoder cores and the MP4 header size (ogfile4224_fx3_v1). --no-meta: J19 for K19 (the MP4 headers keep 3840x2160).
             --rate300: R19 for K19 (the 100M record settings record at 300 Mbps; use a V60 / V90 or CFexpress card).
             There is NO XAVC S-I step in this state: do not record XAVC S-I 4K while it is applied.
  putback4224  the reverse: S17, K20 (R20 with --rate300), K17, H6, N17 (N17 also puts back the first kit's D16).
  realrows   apply with H5 in place of L5: the new sensor side with the proven 3840x2560 output size and encoder steps (and S16, I19 as
             apply). The file is 3840 x 2560, made from 4224 x 2816 real pixels at scale 1.1 both ways (the default state squeezes the rows
             to 2,392 first). It is the smaller test: only H5 is new in it. It RAN on an NTSC FX3 (issue 11: records, plays, live view
             right). realrows-putback undoes it.
The three states share sites: put one back (or pull the battery for 10 seconds) before applying another. A step of one state on a camera
holding another writes nothing and says so.

Rules it keeps:
- It writes only after the read-only check of this kit says VERDICT READY: in the same session (the default), or, with --replug, the
  newest saved check_readonly.
- It stops at the first step that does not end in DONE or NOTHING TO DO, and says what state that leaves.
- Each step is one pinned library; the runner (fx3_run.py) refuses any other bytes (in one session: each write must be that step's
  pinned library, in the planned order).
Nothing is written to a firmware file or to the camera's settings. What is written lives in the running camera's memory. A cold
boot (battery out for 10 seconds) removes it. On the A7S III the power switch removed it as well, so keep the FX3 switched on from
the first step to the last.
"""
import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "CT1_usb_first_contact"))
sys.path.insert(0, str(HERE))
import ct1_common as c  # noqa: E402
import fx3_run  # noqa: E402
import what_it_says  # noqa: E402

FIRMWARE = fx3_run.FIRMWARE
FIRMWARES = fx3_run.FIRMWARES
STEPS = {"apply": ("L5", "L16", "L19"), "putback": ("L20", "L17", "L6"), "screen": ("S16",), "screen-putback": ("S17",),
         "playback": ("P29",), "playback-putback": ("P30",),
         # the 4224x2816 state (memory first, as the FX6 kit) and its sensor step alone into the 3840x2560 file
         # N16 / N17 since 2026-11-29 (F1263, issue 11): D16 put the HD layout over its block and movie mode froze; D16 / D17 stay pinned, unused
         "apply4224": ("N16", "H5", "K16", "K19"), "putback4224": ("K20", "K17", "H6", "N17"),
         "realrows": ("H5", "L16", "L19"), "realrows-putback": ("L20", "L17", "H6"),
         # Open-gate dead/hot-pixel fix (ddxbase_fx3_v1; offline-emulated only, NOT yet run on a physical FX3 / FX3A)
         "ddxbase-check": ("b15",), "ddxbase": ("b15", "a16", "b16"), "ddxbase-putback": ("b17", "a17"),
         # the temporal step (V16, nrvoff_fx3_v1) of kits before 1.5 is NOT applied any more: its byte 0x1435ce3 lies in the block the camera saves (0x1435c36, item 0x30072),
         # so a battery pull does not undo it. V17 puts it back; clear-temporal-nr-setting is V17 alone (README, The saved noise reduction setting)
         "nr-off": ("Y16",), "nr-putback": ("Y17", "V17"), "clear-temporal-nr-setting": ("V17",),
         # De-Squeeze AF/Tracking Fix & 1.7x/1.8x Ratios (OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE)
         "desqueeze-af-check": ("d43",), "desqueeze-af": ("d43", "d44"), "desqueeze-af-putback": ("d45",),
         "anamorphic-17-18x-check": ("d46",), "anamorphic-17-18x": ("d46", "d47"), "anamorphic-17-18x-putback": ("d48",)}
APPLIES = {"apply": "putback", "apply4224": "putback4224", "realrows": "realrows-putback"}     # the open-gate states and their put backs
NR_STATES = ("nr-off", "nr-putback")
CLEAR_NRV = "clear-temporal-nr-setting"
CLEAR_NRV_LINES = [
    "The noise reduction steps of kits before 1.5 also switched TEMPORAL noise reduction off (V16), with one byte that the camera SAVES. Taking the",
    "  battery out does not undo it: a camera that ever had 'noise reduction off' from such a kit may still record without it.",
    "  V17 writes that byte back to the camera's own 0, and only if it reads 1. If it is 0 already it says NOTHING TO DO.",
    "  Emulated only: we know of no run of this step on an FX3 or FX3A."]
NRV_SAVE_LINES = [
    "The saved temporal noise reduction switch (V17): if that step said NOTHING TO DO, it was at the camera's own value and you are finished.",
    "If it said DONE, the camera still has to save the new value:",
    "  1. Unplug USB. Go to Movie (MODE button) and leave the live view running for about 20 seconds.",
    "  2. Open the MENU, change any one setting and change it back. Then take one still photo.",
    "  3. Switch the camera off with the POWER SWITCH and wait 10 seconds.",
    "  4. To check: take the battery out for 10 seconds, put it back, switch on, and run clear_temporal_nr_setting. It must say NOTHING TO DO.",
    "     If it says DONE again, the old value had come back: repeat 1 to 4.",
    "  (On an A7 IV this made another byte of the same block stay cleared; switching off and on alone did not.)"]
DDX_STATES = ("ddxbase-check", "ddxbase", "ddxbase-putback")
DSQ_OSD_STATES = ("desqueeze-af-check", "desqueeze-af", "desqueeze-af-putback",
                  "anamorphic-17-18x-check", "anamorphic-17-18x", "anamorphic-17-18x-putback")
SI_STATES = ("apply", "putback", "realrows", "realrows-putback")                                  # the states with the XAVC S-I step (3840x2560 output)
FIT_4224 = fx3_run.FIT_4224


def nr_steps(applying, nr_off, nrs_off, lim28_off, standalone=False):
    """Noise-reduction steps in apply (forward) or put-back (reverse) order; spatial + LIM28 share Z16/Z17. The put back of the whole
    set (no single switch named, or --nr-off) ends with V17, for a camera that had the temporal step of a kit before 1.5."""
    any_flag = nr_off or nrs_off or lim28_off
    nrs = nrs_off or nr_off or (standalone and not any_flag)
    lim = lim28_off
    seq = ("Z16",) if (nrs and lim) else ("Y16",) if nrs else ("U16",) if lim else ()
    return seq if applying else tuple(k[:-2] + "17" for k in seq) + (("V17",) if nr_off or (standalone and not any_flag) else ())
RUNNER = HERE / "fx3_run.py"
LISTER = HERE.parent / "CT1_usb_first_contact" / "ct1_stage2_service.py"
STILL = "a still-image mode (press MODE, choose Program Auto, Aperture Priority, Shutter Priority or Manual Exposure with the control wheel, press its centre)"
MOVIE = ("Movie (press MODE, choose Movie with the control wheel, press its centre; File Format XAVC HS 4K, XAVC S 4K or XAVC S-I 4K, "
         "24p, or 30p (NTSC) / 25p (PAL))")


def say(text=""):
    print(text, flush=True)


def sessions():
    """Saved sessions of this kit, newest first: (folder, manifest)."""
    root = c.PRIVATE_ROOT
    out = []
    if root.is_dir():
        for folder in sorted((p for p in root.iterdir() if p.is_dir() and p.name.startswith("CT6_")), reverse=True):
            try:
                out.append((folder, json.loads((folder / "manifest.json").read_text(encoding="utf8"))))
            except (OSError, ValueError):
                continue
    return out


def last_check(expected_build=None):
    """The newest saved read-only check of this kit that fetched a result: (folder name, ready?) or None. A check that stopped before the
    camera answered (no driver yet, no camera seen, an old result on the RAM disk) says nothing and is skipped. A check made with another
    kit (the A7S III's s3read, the ZV-E1's zvread) does not count: its header is not this helper's."""
    for folder, man in sessions():
        res = man.get("results", {})
        f = (res.get("ct6", {}).get("result") or {}).get("s3")
        if res.get("which") in ("check", "dump") and f:       # a dump makes every check the check makes, and gives the same verdict
            current = any(v in f.get("header", "") for v in ("fx3read_v1 ", "fx3read_v2 ")) and "ILME-FX3 7.02" in f.get("header", "")
            ok = current and bool(f.get("ready")) and not f.get("identity_differs")
            if ok and expected_build is not None:
                ok = (f.get("matched_build") or "fx3_702") == expected_build
            return folder.name, ok
    return None


def last_result_sha():
    """The SHA-256 of the result the newest session fetched: the runner deletes a result left on the RAM disk only if it has this hash."""
    for _, man in sessions():
        try:
            return man["results"]["ct6"]["result"]["sha256"]
        except (KeyError, TypeError):
            continue
    return None


def usb_state():
    r = subprocess.run([sys.executable, "-I", "-B", str(LISTER), "--list"], capture_output=True, text=True, encoding="utf8", errors="replace", cwd=str(LISTER.parent))
    import re
    m = re.search(r"libusb sees: (\d+) Sony mass-storage device\(s\).*?, (\d+) Sony service device\(s\)", r.stdout)
    if not m:
        return "other"
    return "drive" if int(m.group(1)) == 1 and int(m.group(2)) == 0 else "service" if int(m.group(2)) else "other"


def wait_for_drive(first, timeout=600):
    asked, end = False, time.time() + timeout
    while usb_state() != "drive":
        if not asked:
            say()
            if first:
                say("The camera is not showing as a USB drive. Turn it on, in %s, connect USB (USB Connection Mode: Mass Storage)." % STILL)
            else:
                say(">>> Unplug the USB cable from the camera and plug it in again.")
                say(">>> Do NOT power the camera off or pull the battery: that would leave the steps half done.")
            say("Waiting for the camera (Ctrl+C to stop) ...")
            asked = True
        if time.time() > end:
            return False
        time.sleep(2)
    return True


GONE = 8                                          # seconds in a row without the camera on USB that count as an unplug
AWAY = ("(A camera that restarts by itself leaves USB and comes back too. If that takes %d seconds or more, this goes on before you have unplugged "
        "anything, and the dump says so.)" % GONE)


def wait_for_replug(timeout=900, state=None, clock=time):
    """Wait until the cable was out (no camera on USB for GONE seconds in a row) and the camera shows up as a USB drive again. False on
    timeout. When a session ends, the camera leaves USB by itself and is back as a drive within 1 to 3 seconds: that is not a replug. A camera that
    restarts by itself leaves USB and comes back too; when that takes longer it looks like a replug, and the dump tells the two apart."""
    state = state or usb_state
    end, since, out = clock.time() + timeout, None, False
    while clock.time() <= end:
        seen = state()
        if seen == "other":
            since = clock.time() if since is None else since
            out = out or clock.time() - since >= GONE
        elif seen == "drive" and out:
            return True
        elif since is not None and not out:
            since = None
            say("(The camera is back on USB after a moment. After a session it does that by itself, and a camera that restarts does it too: the closing check will")
            say(" say so. Still waiting: unplug the cable and leave it out while you look.)")
        clock.sleep(1)
    return False


class FakeBus:
    """A clock and a USB bus that play a list of (seconds, state): the offline check of wait_for_replug()."""

    def __init__(self, *script):
        self.now, self.script = 0.0, script

    def time(self):
        return self.now

    def sleep(self, seconds):
        self.now += seconds

    def state(self):
        end = 0
        for seconds, seen in self.script:
            end += seconds
            if self.now < end:
                return seen
        return self.script[-1][1]


def replug_selftest():
    global say
    keep, said = say, []
    say = lambda text="": said.append(text)
    cases = []
    try:
        own = ((2, "service"), (3, "other"))                  # the end of a session: testers' A1, A1 II and A9 III were away for 0.8 to 3.1 s
        bus = FakeBus(*own, (999, "drive"))
        cases.append((not wait_for_replug(60, bus.state, bus) and len(said) == 2, "the camera's own re-connect after a session is not taken for a replug"))
        bus = FakeBus(*own, (10, "drive"), (20, "other"), (999, "drive"))
        cases.append((wait_for_replug(60, bus.state, bus) and bus.now >= 35, "a real unplug and replug after it is"))
        bus = FakeBus((1, "service"), (30, "other"), (999, "drive"))
        cases.append((wait_for_replug(60, bus.state, bus) and bus.now >= 31, "a cable pulled at once counts too"))
        bus = FakeBus((5, "drive"), (4, "other"), (10, "drive"), (15, "other"), (999, "drive"))
        cases.append((wait_for_replug(60, bus.state, bus) and bus.now >= 34, "a cable out for 4 seconds does not count, the next time does"))
        bus = FakeBus((5, "drive"), (999, "other"))
        cases.append((not wait_for_replug(60, bus.state, bus), "a camera that does not come back ends in the timeout"))
    finally:
        say = keep
    for ok, what in cases:
        say("%s  closing check: %s" % ("PASS" if ok else "FAIL", what))
    if not all(ok for ok, _ in cases):
        raise SystemExit("STOP: the replug check's self-test failed. Nothing was sent to any device.")


def movie_session(what, shown, steps):
    """The closing read-only session, taken in movie mode: whether the steps are still in place, and the crash record of a camera that restarted by
    itself. (The camera starts its picture in movie mode when it ends.) True / False: still in place or not; None: not known."""
    say()
    say("=" * 78)
    say("One more session, and it only READS: whether the steps are still in place. On the A7S III it is also what corrected the glitchy live view after the apply.")
    say(">>> 1. Unplug the USB cable. Leave it out until step 3.")
    say(">>> 2. Set %s." % MOVIE)
    say("       Look at the rear screen for ten seconds and remember it: right, or glitchy (purple, lower part black)?")
    say(">>> 3. Plug the USB cable in again, still in Movie.")
    say(">>> Do NOT switch the camera off: on the A7S III the power switch removed the patch.")
    say(AWAY)
    say(what_it_says.WAITING)
    if not wait_for_replug():
        say(what_it_says.NOT_BACK)
        say("If the live view is glitchy: start and stop a short recording, or run dump_info in Movie.")
        return None
    fw = shown or fx3_run.ACTIVE_FIRMWARE
    cmd = [sys.executable, "-I", "-B", str(RUNNER), "dump", "--go", "--firmware-shown", fw]
    clear = last_result_sha()
    if clear:
        cmd += ["--clear-result", clear]
    rc = subprocess.run(cmd).returncode
    which, f = step_outcome()
    say()
    if rc or which != "dump" or not f:
        say(what_it_says.NOT_FINISHED)
        say("If the live view is glitchy: start and stop a short recording, or run dump_info in Movie.")
        return None
    in_place, answer = what_it_says.closing(f, steps, fx3_run.SAYS)
    for ln in answer:
        say(ln)
    if in_place is False:
        for ln in what_it_says.TRY_AGAIN:
            say(ln)
        say(">>> Unplug USB now.")
        return False
    decoded = f.get("decoded") or {}
    column = (decoded.get("sensor_registers") or {}).get("closest_column")
    if column != 1:                                  # the open-gate 4K modes (24p, and 30p/25p since 2026-11-26) run sensor register column 1
        say("NOTE: before this session the sensor was not in an open-gate 4K mode (register column %s, not 1)." % column)
        say("      Was the camera in Movie, at 4K 24p, 25p or 30p? If not: set it, replug, and run dump_info once more.")
    if what in ("apply4224", "realrows"):
        blk = ((decoded.get("scaler_state") or {}).get("second_scaler_block") or {}).get("words")
        say("The second scaler's block reads %s; this state as designed: %s (4224 x 2816 from column 8, scale %s)."
            % (blk, FIT_4224, "1" if what == "apply4224" else "1.1 into 3840 x 2560"))
        say("NOT READY in the lines above is expected here: this read-only helper compares with the default state's bytes.")
        say("Each step of the apply checked its own bytes. Before another apply: battery out for 10 seconds, then check_readonly.")
    panel = (decoded.get("display") or {}).get("panel_types")
    if panel:
        say("The rear panel reports type %d (%s). Please send this folder: it settles the FX3's panel shape." % (panel["rear_0x14909e4"], panel["rear_aspect"]))
    say(">>> Unplug USB now. The live view should be right.")
    say("    If it is glitchy when you come back to Movie from a still mode: start and stop a short recording (on the A7S III that")
    say("    corrects it until the next visit to stills). The cause is not known.")
    return in_place


def left_behind():
    """True if the newest session sent its library and did not confirm it deleted (cut off, or the delete got no answer)."""
    for _, man in sessions():
        out = man.get("results", {}).get("ct6", {})
        return bool(out.get("library_sent")) and out.get("library_on_camera_after") is not False
    return False


def step_outcome():
    for _, man in sessions():
        f = man.get("results", {}).get("ct6", {}).get("result", {}).get("s3")
        return (man.get("results", {}).get("which"), f) if f else (None, None)
    return None, None


# ------------------------------------------------------------ one USB session (one_session.py, 2026-11-29)

def check_ready(facts):
    """The read-only check as last_check() reads a saved one: this kit's helper, this camera's software, VERDICT READY. (ok, text)"""
    f = facts.get("s3") or {}
    head = f.get("header", "")
    current = any(v in head for v in ("fx3read_v1 ", "fx3read_v2 ")) and "ILME-FX3 7.02" in head
    ok = bool(facts.get("header_ok")) and current and bool(f.get("ready")) and not f.get("identity_differs")
    if ok and f.get("matched_build") and f["matched_build"] != fx3_run.BUILD:
        return False, "camera matched %s, not %s (%s): nothing is written" % (f["matched_build"], fx3_run.BUILD, fx3_run.ACTIVE_FIRMWARE)
    return ok, "%s%s" % (f.get("verdict", "no verdict line"), "" if ok else ": nothing is written unless the read-only check says READY")


def one_session_plan(steps, applying):
    """The read-only check first for an apply (nothing is written unless it says READY), then the steps.
    Steps that start with their own read-only check (b15, d43, d46) skip the generic check so they can run on top of an applied open-gate state."""
    return (("check",) if applying and steps[0] not in ("b15", "d43", "d46") else ()) + tuple(steps)


def kit_adapter(plan):
    import one_session as osn
    return osn, osn.KitAdapter(fx3_run.R, fx3_run.c, fx3_run, check_ok=check_ready, name="fx3_one_session_%dsteps" % len(plan))


def one_session_selftest(plan):
    """The whole plan as ONE session on the simulated camera (one_session.selftest). Nothing is sent to any device."""
    osn, ad = kit_adapter(plan)
    libs = osn.libraries(plan, ad)
    good, bad = osn.selftest(plan, libs, ad)
    if plan[0] == "check":                                         # this kit's gate: a check that says NOT READY stops before any write
        keep = fx3_run.run_helper

        def not_ready(data):
            if fx3_run.WHICH == "check":
                return b"fx3read fx3read_v2 check for ILME-FX3 7.02; read-only\n== summary\nVERDICT NOT READY (simulated)\n== done\n", "canned"
            return keep(data)
        fx3_run.run_helper = not_ready                             # fx3_run.use() puts this into the runner at each step
        try:
            s, sim, stopped = osn.simulate(plan, libs, ad)
        finally:
            fx3_run.run_helper = keep
        writes = [e["name"] for e in s.events if e["kind"] == "service_out"].count("SET_FILE2")
        (good if stopped and writes == 1 else bad).append("the read-only check says NOT READY: the session stops after it, no write step is sent")
    for line in good:
        say("PASS  one session: " + line)
    for line in bad:
        say("FAIL  one session: " + line)
    if bad:
        raise SystemExit("STOP: the one-session self-test failed. Nothing was sent to any device.")
    say("The %d steps in ONE session on the simulated camera: every check passed. Nothing was sent to any device." % len(plan))


def one_session_apply(what, plan, shown, applying, new_state):
    """Every step in ONE USB session: one wait for the camera, the read-only check first (an apply), no replug. Stops at the first step that
    is not done; a step whose undo did not complete always stops."""
    try:
        ready = wait_for_drive(True)
    except KeyboardInterrupt:
        ready = False
    if not ready:
        say()
        say("STOPPED: the camera did not show up as a USB drive. Nothing was sent.")
        raise SystemExit(1)
    osn, ad = kit_adapter(plan)
    libs = osn.libraries(plan, ad)
    say()
    say("All %d steps in ONE USB connection (no replug)%s. Each library is the pinned one; the session stops at the first step that is not"
        % (len(plan), ", the read-only check first" if plan[0] == "check" else ""))
    say("done. Before it, the whole plan runs on the simulated camera, and each library passes its own refusals and self-test.")
    import platform
    res = osn.run_live(plan, libs, ad, shown, first_clear=last_result_sha(),
                       record={"which": "one_session", "model": fx3_run.MODEL, "build": fx3_run.BUILD, "what": what,
                               "pc": {"platform": platform.platform(), "python": sys.version.split()[0]}})
    rec = res.get("one_session") or {}
    for n, e in enumerate(rec.get("steps", []), 1):
        say("Step %d (%s): %s." % (n, e.get("step"), e.get("text")))
    if rec.get("done") == len(plan):
        return
    n = rec.get("stopped_at")
    say()
    say("STOPPED %s: %s." % ("at step %d (%s)" % (n, plan[n - 1]) if n else "before the first step", res.get("one_session_stop") or "see the lines above"))
    checked = plan[0] == "check" and rec.get("done", 0) >= 1
    written = rec.get("done", 0) - (1 if checked else 0)          # write steps that passed
    if plan[0] == "check" and not checked:
        say("The read-only check did not say READY (or did not finish): NOTHING WAS WRITTEN. Its lines are above.")
        say("Start from a cold boot (battery out for 10 seconds) in %s, and run this again." % STILL)
        say("(If an open-gate state of this kit is applied in this power-on, the check says NOT READY: put it back, or pull the battery, first.)")
    elif written == 0:
        say("No step of this run was %s. To be sure of the camera's state: cold boot it (battery out for 10 seconds)." % ("applied" if applying else "put back"))
        say(what_it_says.IF_IT_RESTARTED)
    else:
        say("Steps before it are %s, the rest are not. To be sure of the camera's state: cold boot it (battery out for 10 seconds)."
            % ("applied" if applying else "put back"))
        say(what_it_says.IF_IT_RESTARTED)
        say("If the camera does not take a second library in one session, run this again after a cold boot with --replug.")
    last = (rec.get("steps") or [{}])[-1].get("ct6") or {}
    if last.get("library_sent") and last.get("library_on_camera_after") is not False:
        say("This step's library may still be on the camera's service partition (a cold boot does not remove it). It is not loaded again")
        say("  by itself, and the next run of any launcher of this kit deletes it before doing anything else.")
    if new_state and written:
        say("(To undo the steps that passed without a cold boot: fx3_apply.py %s; a step with nothing to undo says NOTHING TO DO.)" % APPLIES[what])
    say("Please send the newest folders in camera_private.")
    raise SystemExit(1)


CREDIT = ["%s %s (build %s) - Copyright (C) 2026 Arcane Lantern, https://github.com/ArcaneLantern" % (c.KIT_NAME, c.KIT_VERSION, c.KIT_BUILD),
          "GPL-3.0-only with additional terms (see NOTICE). No warranty: patching a camera is at your own risk."]


def main():
    for line in CREDIT:                                                     # Appropriate Legal Notices (GPL-3.0 section 0; NOTICE term 1b)
        say(line)
    say()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=sorted(STEPS))
    ap.add_argument("--dry-run", action="store_true", help="show the steps and what each would send; nothing is sent")
    ap.add_argument("--no-screen", action="store_true", help="with apply or putback: without the screen step (S16 / S17)")
    ap.add_argument("--no-si", action="store_true", help="with apply or putback: without the XAVC S-I 4K step (I19 / I20)")
    ap.add_argument("--selftest", action="store_true", help="each step's self-test on the simulated camera, and the whole run as ONE simulated session; nothing is sent")
    ap.add_argument("--replug", action="store_true", help="the old way: each step in its own USB session, with an unplug and replug in between "
                                                          "(and the newest saved check_readonly must say READY first)")
    ap.add_argument("--movie-check", action="store_true", help="with apply or screen: end with the read-only session in movie mode (a second connection): are the steps still in place?")
    ap.add_argument("--no-movie-session", action="store_true", help="without the closing read-only session: the default since 2026-11-29 (kept for old launchers)")
    ap.add_argument("--no-meta", action="store_true", help="with apply: the first kit's encoder step (N19), whose MP4 headers keep saying 3840x2160")
    ap.add_argument("--only-24p", action="store_true", help="with apply: the earlier sensor step (O5: 24p only, NTSC only; the one that ran on FX3s) for L5")
    ap.add_argument("--rate300", action="store_true", help="with apply4224 or putback4224: the encoder step R19 / R20, whose 100M record settings record at 300 Mbps")
    ap.add_argument("--nr-off", action="store_true", help="disable spatial NR (Y16/Y17) in video; with a put back also the put back of the temporal step of kits before 1.5 (V17)")
    ap.add_argument("--nrs-off", action="store_true", help="disable spatial NR CamNrs (Y16/Y17, or Z16/Z17 with --lim28-off) in video")
    ap.add_argument("--lim28-off", action="store_true", help="disable high-ISO LIM28 spatial limiter (U16/U17, or Z16/Z17 with --nrs-off/--nr-off)")
    ap.add_argument("--ddxbase", action="store_true", help="with an open-gate apply/putback: include ddxbase_fx3_v1 open-gate dead/hot-pixel fix (b15/a16/b16 apply, b17/a17 putback; offline-emulated only, NOT yet run on a physical FX3 / FX3A)")
    ap.add_argument("--desqueeze-af", action="store_true", help="with an open-gate apply/putback (or screen): include desqueeze_af_fx3_v1 (d43/d44 apply, d45 putback; OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE)")
    ap.add_argument("--anamorphic-17-18x", action="store_true", help="with an open-gate apply/putback (or screen): include anamorphic_17_18x_fx3_v1 codes 5=1.7x & 6=1.8x (d46/d47 apply, d48 putback; OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE)")
    a = ap.parse_args()
    if a.movie_check and a.no_movie_session:
        raise SystemExit("--movie-check and --no-movie-session say opposite things. Nothing was sent.")
    steps = STEPS[a.what]
    state = a.what in APPLIES or a.what in APPLIES.values()          # an open-gate state or its put back
    if a.no_screen and not state:
        raise SystemExit("--no-screen goes with the apply or the put back of a state. Nothing was sent.")
    if a.no_si and a.what not in SI_STATES:
        raise SystemExit("--no-si goes with apply, putback, realrows or realrows-putback (the 4224x2816 state has no XAVC S-I step). Nothing was sent.")
    if a.no_meta and a.what not in APPLIES:
        raise SystemExit("--no-meta goes with apply, apply4224 or realrows (the put back L20 / K20 puts back either encoder step). Nothing was sent.")
    if a.rate300 and (a.what not in ("apply4224", "putback4224") or a.no_meta):
        raise SystemExit("--rate300 goes with apply4224 or putback4224, and not with --no-meta. Nothing was sent.")
    if a.only_24p and a.what != "apply":
        raise SystemExit("--only-24p goes with apply (the put back L6 puts back either sensor step). Nothing was sent.")
    if a.ddxbase and not state:
        raise SystemExit("--ddxbase goes with an open-gate apply or put back (use ddxbase / ddxbase-putback standalone). Nothing was sent.")
    if (a.desqueeze_af or a.anamorphic_17_18x) and not (state or a.what in ("screen", "screen-putback", "desqueeze-af", "desqueeze-af-putback", "anamorphic-17-18x", "anamorphic-17-18x-putback")):
        raise SystemExit("--desqueeze-af / --anamorphic-17-18x go with an open-gate apply/putback, screen, desqueeze-af or anamorphic-17-18x. Nothing was sent.")
    any_nr = a.nr_off or a.nrs_off or a.lim28_off
    if a.what == CLEAR_NRV and (any_nr or a.ddxbase):
        raise SystemExit("%s goes alone: leave out the other steps' options. Nothing was sent." % CLEAR_NRV)
    if any_nr and a.what in ("ddxbase-check", "desqueeze-af-check", "anamorphic-17-18x-check"):
        raise SystemExit("%s is read-only; NR flags apply to write forms only. Nothing was sent." % a.what)
    if a.no_meta:
        steps = tuple({"L19": "N19", "K19": "J19"}.get(k, k) for k in steps)
    if a.rate300:
        steps = tuple({"K19": "R19", "K20": "R20"}.get(k, k) for k in steps)
    if a.only_24p:
        steps = tuple("O5" if k == "L5" else k for k in steps)
    with_screen = state and not a.no_screen
    if state and with_screen:
        steps = steps + STEPS["screen"] if a.what in APPLIES else STEPS["screen-putback"] + steps
    with_si = not a.no_si and a.what in SI_STATES    # XAVC S-I 4K: last on apply (a refusal there leaves the other steps applied), first on put back
    if with_si:
        steps = steps + ("I19",) if a.what in APPLIES else ("I20",) + steps
    applying = a.what in APPLIES or a.what in ("screen", "playback", "nr-off", "ddxbase", "desqueeze-af", "anamorphic-17-18x")
    if a.desqueeze_af or a.anamorphic_17_18x:
        want_af = a.desqueeze_af or ("d44" in steps) or ("d45" in steps)
        want_x = a.anamorphic_17_18x or ("d47" in steps) or ("d48" in steps)
        base = tuple(k for k in steps if k not in ("d43", "d44", "d45", "d46", "d47", "d48"))
        if applying:
            dsq_seq = (("d43", "d44") if want_af else ()) + (("d46", "d47") if want_x else ())
            steps = base + dsq_seq
        else:
            dsq_seq = (("d48",) if want_x else ()) + (("d45",) if want_af else ())
            steps = dsq_seq + base
    if a.ddxbase:
        steps = steps + STEPS["ddxbase"] if a.what in APPLIES else STEPS["ddxbase-putback"] + steps
    if a.what in NR_STATES:
        steps = nr_steps(a.what == "nr-off", a.nr_off, a.nrs_off, a.lim28_off, standalone=True)
    elif any_nr:
        extra_nr = nr_steps(applying, a.nr_off, a.nrs_off, a.lim28_off, standalone=False)
        steps = steps + extra_nr if applying else extra_nr + steps
    closing = a.what in APPLIES or a.what == "screen"  # the closing read-only session in Movie: only after the open-gate or screen steps
    new_state = a.what in ("apply4224", "realrows")
    for k in steps:                                  # every library must be the pinned one before anything starts
        name, sha, _ = fx3_run.WRITE_STEPS[k]
        p = fx3_run.S3 / name
        if not p.is_file() or c.sha256(p.read_bytes()) != sha:
            raise SystemExit("%s is missing or is not the pinned build. Nothing was sent." % name)
    movie = closing and a.movie_check
    plan = one_session_plan(steps, applying)
    say("FX3 7.02 / FX3A 2.02, %s: %d steps, %s" % (a.what, len(steps), "one USB session per step, with a replug in between" if a.replug else
                                                    "all in ONE USB session" + (", after the read-only check in the same session" if plan[0] == "check" else "")))
    if not a.replug and plan[0] == "check":
        say("  0. check  %s  (library %s...)" % ("the read-only check: nothing is written unless it says VERDICT READY", fx3_run.PINS["check"][1][:16]))
    for n, k in enumerate(steps, 1):
        say("  %d. %s  %s  (library %s...)" % (n, k, fx3_run.WRITE_STEPS[k][2], fx3_run.WRITE_STEPS[k][1][:16]))
    if movie:
        say("  then one read-only session (dump) in Movie: whether the steps are still in place (on the A7S III it also corrected the glitchy live view after the apply). Nothing is written in it.")
    elif a.movie_check:
        say("  (--movie-check goes with apply or screen: there is no closing session after %s)" % a.what)
    if a.dry_run or a.selftest:
        mode = "--selftest" if a.selftest else "--dry-run"
        for k in (plan if not a.replug else steps):
            say()
            say("--- %s, %s:" % (k, "its self-test on the simulated camera" if a.selftest else "what the session would send"))
            r = subprocess.run([sys.executable, "-I", "-B", str(RUNNER), k, mode], capture_output=True, text=True, encoding="utf8", errors="replace")
            out = (r.stdout.rstrip() or r.stderr.rstrip()).splitlines()
            say("\n".join(out[-4:] if a.selftest else out))
            if r.returncode or (a.selftest and not any("all checks passed" in x for x in out)):
                raise SystemExit("STOP: %s's %s failed:\n%s" % (k, mode, (r.stderr or r.stdout)[-1200:]))
        if not a.replug:
            say()
            one_session_selftest(plan)
        if movie:
            replug_selftest()
        say()
        say("Self-test only: nothing was sent to any device." if a.selftest else "Dry run only: nothing was sent to any device.")
        return
    chk = last_check()
    if a.replug and applying and (chk is None or not chk[1]):     # in one session the check runs first in the same connection instead
        raise SystemExit("The newest saved read-only check of this kit %s. Run check_readonly first and get VERDICT READY. Nothing was sent."
                         % ("does not exist" if chk is None else "(%s) does not say READY" % chk[0]))
    say()
    if a.what == "ddxbase-check":
        say("This is READ-ONLY (zero memory writes): it checks all 4 guards, 39 cave words and 1 commit word of ddxbase_fx3_v1.")
    else:
        say("This WRITES into the running camera's memory (not its firmware%s)." % ("; V17 changes a switch that the camera saves" if "V17" in steps else ", not its settings"))
    if a.what in DSQ_OSD_STATES or a.desqueeze_af or a.anamorphic_17_18x:
        say("DE-SQUEEZE AF / 1.7x-1.8x RATIOS (desqueeze_af_fx3_v1 / anamorphic_17_18x_fx3_v1): OFFLINE-EMULATED ONLY — NOT YET RUN ON PHYSICAL HARDWARE.")
        say("  Volatile coprocessor RAM only (zero flash/NVRAM writes; battery out for 10 seconds returns stock).")
    if a.what in DDX_STATES or a.ddxbase:
        say("OPEN-GATE DEAD/HOT-PIXEL FIX (ddxbase_fx3_v1): OFFLINE-EMULATED ONLY — NOT YET RUN ON A PHYSICAL FX3 OR FX3A.")
        say("  The identical IMX510 mechanism was hardware-proven on ZV-E1 2.02 (ArcaneLantern/zve1-open-gate-test#34).")
        say("  Atomic 2-step build in cpapp-b.bin RAM: step 1 writes 39 cave words at 0xacaf40..0xacafdc (a16), step 2 writes 1 commit word at 0x79655c (b16)")
        say("  so open-gate 0x8c0/0x28c0/0x820/0x2820 redirects its DDX defect lookup to Sony's full-sensor 0x8000 BASE list; stock modes pass through untouched.")
        say("  Put back restores 0x79655c FIRST (b17), then zeroes the cave (a17). A cold boot (battery out for 10 seconds) also returns it to stock.")
    if a.what in ("playback", "playback-putback"):
        say("The playback step is NEW and has NOT RUN ON ANY CAMERA. It changes four instructions of av-cam.bin (the kernel's AV code) and one")
        say("  word of its decode table. Its library checks the whole code page against the firmware file, reads the processors' cache type,")
        say("  and refuses unless it can make every processor fetch the new instructions; it then writes the instructions first and the")
        say("  table word last (put back: the table word first). If anything is not as expected it writes nothing.")
    elif a.what == "apply4224":
        say("THE CORRECTED 4224x2816 STATE HAS NOT RUN ON AN FX3 YET. The first kit (output planes D16) froze in movie mode (issue 11):")
        say("  D16 left the HD layout over its memory block. This kit uses N16 instead (the HD layout's last unused slot as a spacer); the same")
        say("  twelve words ran on a PAL ZV-E1 (0 bad frames in 3,108). Its sensor step H5 recorded on an NTSC FX3 in the realrows test.")
        say("  New here: N16, the output size (K16) and the encoder side on both encoder cores (%s). If the camera stops, restarts or shows"
            % ("R19, 300 Mbps" if a.rate300 else "J19" if a.no_meta else "K19"))
        say("  no picture: that is a result too; see below.")
    elif a.what == "realrows":
        say("This test RAN on an NTSC FX3 (issue 11: records, plays, live view right). Only its first step (H5) differs from the default state.")
    elif a.what == "nr-off":
        say("Noise reduction levers (video): %s. Works standalone or together with open gate." % ", ".join(steps))
    elif "V17" in steps:
        for line in CLEAR_NRV_LINES:
            say(line)
    elif a.what in DDX_STATES or a.what in DSQ_OSD_STATES:
        pass
    elif applying:
        say("The first kit ran on an FX3 (2026-11-24): open gate recorded and the screen showed 3:2. New since then and not run yet: step L19")
        say("  also makes the MP4 headers say 3840x2560 (use --no-meta for the first kit's encoder step), and since 2026-11-26 the open gate")
        say("  covers 29.97p (NTSC) and 25p (PAL) as well as 24p: the 25p sensor design ran on a tester's FX3, 29.97p has not run")
        say("  (use --only-24p for the earlier sensor step, 24p and NTSC only).")
    else:
        say("It has to follow an apply of this kit.")
    say("A cold boot (battery out for 10 seconds) returns the camera to stock. On the A7S III the power switch did too:")
    say("so KEEP THE CAMERA SWITCHED ON from now until the script says it is finished.")
    if "V17" in steps:
        say("(One exception: the camera keeps the temporal noise reduction switch, whatever you do with the battery. See above.)")
    if a.what in ("playback", "playback-putback"):
        say("Before you go on: a charged battery, %s, and the camera NOT in playback (no clip open)." % STILL)
    elif a.what in APPLIES:
        say("Before you go on: %s, a charged battery," % STILL)
        say("and a camera that was cold booted and has not been in Movie or S&Q since. (If it starts in Movie: choose a still mode,")
        say("pull the battery for 10 seconds, put it back and switch on: it starts in the still mode.)")
        say("  FX3A 2.02 note: if service mode does not open after a cold boot, switch to Movie and back to Still once before plugging USB.")
        say("(If this state is already applied in this power-on, its steps will say NOTHING TO DO: that is fine. If ANOTHER open-gate state is")
        say(" applied, the first step that meets it stops and writes nothing: put that state back, or pull the battery for 10 seconds, first.)")
    else:
        say("Before you go on: a charged battery, and %s." % STILL)
    shown = input("Firmware version in the camera's menu (7.02 for FX3, 2.02 for FX3A): ").strip()
    if shown not in fx3_run.SUPPORTED_FIRMWARES:
        raise SystemExit("Not 7.02 (FX3) or 2.02 (FX3A). Nothing was sent.")
    fx3_run.set_target_firmware(shown)
    if a.replug and applying:
        chk_build = last_check(fx3_run.BUILD)
        if chk_build is None or not chk_build[1]:
            raise SystemExit("The newest saved read-only check of this kit (%s) does not match %s (%s). Run check_readonly first and get VERDICT READY. Nothing was sent."
                             % (chk_build[0] if chk_build else "none", fx3_run.MODEL, shown))
    if input("Type YES to write to the camera's memory: ").strip() != "YES":
        raise SystemExit("Not confirmed. Nothing was sent.")
    if not a.replug:
        one_session_apply(a.what, plan, shown, applying, new_state)
    for n, k in enumerate(steps if a.replug else (), 1):
        if not wait_for_drive(n == 1):
            raise SystemExit("The camera did not show up as a USB drive. Stopped before step %d (%s)." % (n, k))
        say()
        say("=" * 78)
        say("Step %d of %d: %s, %s" % (n, len(steps), k, fx3_run.WRITE_STEPS[k][2]))
        cmd = [sys.executable, "-I", "-B", str(RUNNER), k, "--go", "--writes-memory", "--firmware-shown", shown]
        clear = last_result_sha()
        if clear:
            cmd += ["--clear-result", clear]
        rc = subprocess.run(cmd).returncode
        which, f = step_outcome()
        if rc or which != k or not f or not f.get("ok"):
            say()
            say("STOPPED at step %d (%s): %s" % (n, k, "the session did not finish" if rc or which != k or not f else "outcome " + f["outcome"]))
            if n == 1:
                say("No earlier step of this run was %s. To be sure of the camera's state: cold boot it (battery out for 10 seconds)." % ("applied" if applying else "put back"))
            else:
                say("Steps before it are %s. To be sure of the camera's state: cold boot it (battery out for 10 seconds)." % ("applied" if applying else "put back"))
            say(what_it_says.IF_IT_RESTARTED)
            if left_behind():
                say("This step's library may still be on the camera's service partition (a cold boot does not remove it). It is not loaded again")
                say("  by itself, and the next run of any launcher of this kit deletes it before doing anything else.")
            if new_state and n > 1:
                say("(To undo the steps that passed without a cold boot: fx3_apply.py %s; a step with nothing to undo says NOTHING TO DO.)" % APPLIES[a.what])
            say("Please send the newest folders in camera_private.")
            raise SystemExit(1)
    say()
    say("All %d steps passed (%s)." % (len(steps), a.what))
    if applying:
        for line in what_it_says.done_means(steps, fx3_run.SAYS, screen=a.what == "screen"):
            say(line)
    if any(k[0] in "YUZ" for k in steps):
        say("Noise reduction levers %s: %s. A cold boot (battery out for 10 seconds) or putback returns them to stock."
            % ("applied" if applying else "put back", ", ".join(k for k in steps if k[0] in "YUZ")))
    if "V17" in steps:
        for line in NRV_SAVE_LINES:
            say(line)
    if any(k in ("a16", "b16", "a17", "b17") for k in steps):
        say("Open-gate dead/hot-pixel fix (ddxbase_fx3_v1) %s. Put back with ddxbase-putback or a 10-second battery pull."
            % ("applied" if applying else "put back"))
    if a.what == "apply4224":
        say("THE 4224x2816 STATE. Record a few seconds in XAVC HS 4K at 24p first, stop, and check the clip on a computer; then XAVC S 4K.")
        say("  Expected: a 4224 x 2816 file, the central 4224 x 2816 of the sensor pixel for pixel, at the record setting's bit rate%s;"
            % (" (300 Mbps on the 100M settings)" if a.rate300 else ""))
        say("  24p, and 30p (NTSC) / 25p (PAL). The MP4 headers %s."
            % ("keep 3840x2160: MediaInfo shows the stream's 4224x2816" if a.no_meta else "say 4224x2816 (3:2); Sony's XML still says 3840x2160 16:9"))
        say("  Do NOT record XAVC S-I 4K in this state (it has no S-I step), and do NOT play clips back on the camera (as in the default state).")
        say("  Please report: does it record and stop by itself; the clip (or MediaInfo's text); whether some frames have a band of wrong rows at the")
        say("  top or bottom (about 300 rows: a plane of the old size still in use; go to a still mode and back to Movie, or record again, and say if")
        say("  it goes); the live view; anything the camera says. And send camera_private.")
    elif a.what == "realrows":
        say("THE REAL-ROWS TEST. Record a few seconds in XAVC HS 4K at 24p. Expected: a 3840 x 2560 file as in the default state, a little")
        say("  sharper down the frame (2,816 real rows where the default state has 2,392), with 8 sensor columns and rows left out at each edge.")
        say("  Do NOT play clips back on the camera. Please report: does it record; the clip; the live view; and send camera_private.")
        say("  If this works, apply4224 is the next test.")
    if applying and a.what == "apply":
        if a.no_meta:
            say("The files' MP4 headers say 3840x2160 (--no-meta): editors may open them squeezed; a remux to 3840x2560 fixes that.")
        else:
            say("The files' MP4 headers (tkhd, stsd, Sony's PROF) now say 3840x2560: editors should open them at 3:2 without a remux.")
            say("  Sony's XML (in the file and the sidecar) still says 3840x2160, 16:9.")
        if a.only_24p:
            say("--only-24p: the sensor is open gate at 24p only. Do not record at 25p or 30p: the picture would be the 16:9 band stretched.")
        else:
            say("Open gate at 24p and at 30p (NTSC) / 25p (PAL): change the frame rate in the menu; no new apply is needed. 30p is new: please")
            say("  report a 30p clip (MediaInfo: size, frame rate) and whether the picture is the whole sensor, like 24p.")
        if with_si:
            say("XAVC S-I 4K (new, not run yet): it should now record 3840x2560 too, at the menu's bit rate (the same bits for a bigger")
            say("  picture). Set Proxy Recording Off; use a fast card (V90 SD or CFexpress). Do not choose S-I 50p or 60p while it is applied: they")
            say("  will not record. Please report the S-I clip's size, codec and bit rate (MediaInfo), and a control clip in XAVC HS 4K.")
        say("DO NOT PLAY CLIPS BACK ON THE CAMERA while it is applied: on two FX3s an open-gate clip showed 'unable to display', and")
        say("  a second try froze the camera until the battery was pulled. Check the clips on a computer. (The optional, untested")
        say("  playback step is meant to fix this: fx3_apply.py playback / playback_fix_apply.)")
    if with_screen and (a.what in APPLIES or a.what == "screen"):
        say("The screen step: in Movie the rear screen should now show the whole picture at 3:2. On a 4:3 screen (what the FX3's")
        say("  1.44M-dot panel is expected to be) there are thin black bars above and below; on a 3:2 screen it fills it. A circle should look round.")
        say("  De-Squeeze Display (MENU > Setup > Display Option > De-Squeeze Display) now de-squeezes the 3:2 picture:")
        say("  1.3x shows 1.95:1, 1.5x 2.25:1, 1.6x 2.475:1, 2.0x 3:1 (the whole frame; the stock centre crop is off). The file does not change.")
        say("  While it is applied every 16:9 picture is shown as if it were this 3:2 picture (other movie formats look wrong on the screen).")
        say("  Please report: the screen with De-Squeeze Display Off and at each factor (a photo of something round helps), and the focus frames.")
    if a.what == "playback":
        say("The camera's playback decoder now opens the A7 IV's 7690x4320 channel (the one the A7 IV plays 3840x2560 clips with).")
        say("Please test, in this order, and write down what each does:")
        say("  1. Unplug USB. Press the playback button and open an ordinary clip (16:9, e.g. 4K or HD, recorded without the open-gate state).")
        say("  2. Then ONE open-gate 3840x2560 clip. If it says 'Unable to display': do NOT try again (a retry froze an FX3 before);")
        say("     leave playback and report. If the camera freezes: pull the battery for 10 seconds.")
        say("  3. If it plays: does it show the whole 3:2 frame, and does it play to the end?")
        say("Then send the newest folders in camera_private. To put it back: playback-putback, or battery out for 10 seconds.")
    elif a.what == "playback-putback":
        say("The playback decoder is stock again (4096x2160).")
    if closing:
        if not movie:
            say(">>> BEFORE you unplug: set %s. Then unplug USB." % MOVIE)
            say("    If the live view is glitchy: start and stop a short recording, or run dump_info in Movie.")
            for line in what_it_says.TO_FIND_OUT:
                say(line)
        elif movie_session(a.what, shown, steps) is False:
            return
        say()
        say("Use only XAVC HS 4K, XAVC S 4K%s at %s while it is applied: 50p and faster are not open gate (they are refused when recording),"
            % ("" if not with_si else " or XAVC S-I 4K", "24p (23.98p)" if a.only_24p else "24p, or 30p (NTSC) / 25p (PAL)"))
        say("  and on the A7S III 60p distorted the picture and crashed the camera.")
        for line in what_it_says.if_it_restarts("Choose a still mode, replug USB"):
            say(line)
        say("To return to stock: battery out for 10 seconds.")
    elif applying:                                     # one of the steps without a closing session
        for line in what_it_says.if_it_restarts("Choose a still mode, replug USB"):
            say(line)


if __name__ == "__main__":
    main()
