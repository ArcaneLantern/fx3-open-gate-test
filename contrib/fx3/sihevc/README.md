# HEVC All-Intra XAVC S-I 4K (`ogfilesih2560_fx3_v1`, steps `Q19` / `Q20`)

Status: **Offline-emulated only in Unicorn ARM64 (8/8 PASS); NOT YET RUN ON PHYSICAL FX3 / FX3A HARDWARE.**
Ported from the hardware-proven ZV-E1 `ogfilesih2560_zv_v1` design (ZV-E1 PR `#36`) and upstream A7 IV / A7C II `ogfilesih2560p1` design.

## What It Does
Turns the camera's **XAVC S-I 4K** menu format (at **23.98p**, **25p**, and **29.97p**) into **HEVC 4:2:2 10-bit All-Intra** (I-pictures only, `M=1, N=1, Nd=1`, `hvc1` MP4) at **3840 x 2560** using **44 data-only sites (0 code sites)**:
- `libmpr.so` (2 data sites, 9 bytes):
  - `0x2cb1e0` (8 B): `g_videoParamComb` row 9 codec `0` (AVC) -> `1` (HEVC) and `3840x2160` -> `3840x2560`.
  - `0x2d3290` (1 B): MP4 track byte jump table (`0x2d3288`) row 9 entry `0x76` -> `0x6c` (routes to row 7 `hvc1` 4:2:2 10-bit, picking up the `3840x2560` height immediate at `0x220074` patched by `L19`).
- `av-cam.bin` (42 data sites, 291 bytes):
  - Repoints the 6 XAVC S-I 4K movie descriptors (`#112..#117`, keys `105204..105209`: 29.97p, 25p, 23.98p) to Sony's 3 dormant `5760x3240` HEVC 4:2:2 10-bit profiles (`100900` 29.97p, `100901` 25p, `101000` 23.98p), rewritten to `3840x2560` two-core landing (`+0x4c = 5760`, `+0x56 = 1280`, `M=1, N=1, Nd=1`).

## Compatibility & Stacking
- **0 overlapping sites** with `ogfile2560_hs_s_fx3_v1/v2/v3` (`L19`/`N19`), `avdec32_fx3_v1` (`P29`), or `hbr` (`E19`).
- **Replaces AVC XAVC S-I (`I19`, `ogfilesi2560_fx3_v2`)**: if `I19` is already applied, `Q19` refuses cleanly with 0 writes.
- Use with `3840x2560` open gate (`L19`):
  - Single session: `python windows/tools/camera_tests/CT6_memory_read_check/fx3_apply.py apply --sihevc` (put back with `putback --sihevc`)
  - Or standalone after `apply --no-si`: `fx3_apply.py sihevc` (`Q19`) / `fx3_apply.py sihevc-putback` (`Q20`), or via `macos/sihevc_{apply,putback}.command`, `windows/sihevc_{apply,putback}.cmd`, `linux/sihevc_{apply,putback}.sh`.
- RAM-only; put back or a 10-second battery pull returns the camera to stock.

## Verification
- **Offline Unicorn ARM64 emulation (8/8 PASS)** in `emulation_result_sihevc.txt` (reproducible with `FX3_FW_DIR=/path/to/0700_part_image/dev python -I -B contrib/fx3/sihevc/build_sihevc.py --verify-only`):
  - **A1–A3:** Unicorn execution of `libmpr.so` `0x21fec4` across all 13 rows (`row 9` becomes `hvc1 4:2:2 10-bit 3840x2560`; rows `1..8, 10..13` unchanged), `g_videoParamComb` row 9 check, and all 63 two-core HEVC profile rules.
  - **B1–B4:** Compiled `libJit_fx3_Q19.so` / `libJit_fx3_Q20.so` apply, re-apply no-op, bit-exact putback on both stock and `L19`-applied memory, refusal tests (including AVC `I19` conflict + 8 corrupted guard/site cases, 0 writes), and bit-exact rollback on `pwrite64` and `pread64` failures.
- **Not yet run on physical FX3 / FX3A hardware.** Hardware proof exists on ZV-E1 2.02 (PR `#36`) and A7 IV / A7C II.
