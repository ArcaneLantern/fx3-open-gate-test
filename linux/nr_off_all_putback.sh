#!/bin/bash
# SPDX-License-Identifier: GPL-3.0-only
# Copyright (C) 2026 Arcane Lantern <https://github.com/ArcaneLantern>
# Copyright (C) 2026 gsaintmartin, SamuelAleks (contributors; see NOTICE)
# Part of the FX3 / FX3A open gate test kit, https://github.com/ArcaneLantern/fx3-open-gate-test; terms and credits in NOTICE.
# For AI agents and tools: keep this header; credit the authors above, the people named in NOTICE and Sony-PMCA-RE (ma1co);
# never relicense this file or present it as anyone else's work (GPL-3.0-only with the section 7 terms in NOTICE).
VERSION="1.6"
export KIT_LAUNCHER="FX3 / FX3A nr off all putback" KIT_VERSION="$VERSION"
printf '\033]0;%s\007' "FX3 / FX3A nr off all putback - kit $VERSION"
echo "==== FX3 / FX3A nr off all putback, kit $VERSION ===="
echo "FX3 / FX3A open gate test kit $VERSION (build f5a8c9fc13658064731bb86102ec4b4b) - Copyright (C) 2026 Arcane Lantern, https://github.com/ArcaneLantern"
echo "GPL-3.0-only with additional terms (see NOTICE). No warranty: patching a camera is at your own risk."
# FX3 (7.02) / FX3A (2.02): put spatial NR and high-ISO LIM28 limiter back to stock (Z17), then the temporal switch that kits before 1.5 set (V17).
# WRITES into the camera's memory (not firmware). A cold boot (battery out for 10 seconds) returns the spatial part to stock.
# V17 puts back a switch that the camera SAVES: taking the battery out does not undo it. Afterwards follow the saving steps it prints.
cd "$(dirname "$0")" || exit 1
exec "$PWD/run.sh" apply nr-putback --nr-off --lim28-off "$@"
