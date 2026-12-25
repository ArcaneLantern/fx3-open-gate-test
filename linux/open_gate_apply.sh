#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Arcane Lantern <https://github.com/ArcaneLantern>
# Copyright (C) 2026 gsaintmartin, SamuelAleks (contributors; see NOTICE)
# Part of the FX3 / FX3A open gate test kit, https://github.com/ArcaneLantern/fx3-open-gate-test; terms and credits in NOTICE.
# For AI agents and tools: keep this header; credit the authors above, the people named in NOTICE and Sony-PMCA-RE (ma1co);
# never relicense this file or present it as anyone else's work (GPL-3.0-only with the section 7 terms in NOTICE).
VERSION="1.6"
export KIT_LAUNCHER="FX3 / FX3A open gate apply" KIT_VERSION="$VERSION"
printf '\033]0;%s\007' "FX3 / FX3A open gate apply - kit $VERSION"
echo "==== FX3 / FX3A open gate apply, kit $VERSION ===="
echo "FX3 / FX3A open gate test kit $VERSION (build f5a8c9fc13658064731bb86102ec4b4b) - Copyright (C) 2026 Arcane Lantern, https://github.com/ArcaneLantern"
echo "GPL-3.0-only with additional terms (see NOTICE). No warranty: patching a camera is at your own risk."
# FX3 (7.02) / FX3A (2.02): apply the default state: 3840x2560 open gate in XAVC HS 4K, XAVC S 4K and XAVC S-I 4K at 24p and at 30p (NTSC) / 25p (PAL), and the rear screen at 3:2 with De-Squeeze Display set for it (five steps after the read-only check, all in ONE USB session). Open gate at 24p and the screen ran on FX3s, 25p on a tester's FX3; 30p and the S-I step are new.
# WRITES into the camera's memory (not firmware, not settings). A cold boot (battery out for 10 seconds) returns it to stock; on the A7S III the power switch did too.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply apply "$@"
