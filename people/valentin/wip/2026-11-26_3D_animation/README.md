# NeuroTact 3D animations for the presentation (draft, unvalidated)

Made on 2026-11-26 with Claude Code (PyVista → MP4). Work in progress: not a team fact.

| File | Content |
|---|---|
| `neurotact_loop.py` → `neurotact_loop_V3.mp4` | **V3 (current)**: full closed loop, 8 steps — intent in M1 (Utah) → M1 chip → wireless out → robot-side computer → UR arm + Ability Hand → thumb/index pressure sensors → back through the skin → S1 chip → ICMS on the S1 shanks. 32 s (draft) / 60 s (final); "STEP n / 8" panel with technical notes |
| `neurotact_loop_V2.mp4` | V2 of the loop (24 s, 720p) |
| `V1/` | V1 of the loop (script + video), kept as is |
| `neurotact_flythrough.py` → `neurotact_flythrough_draft.mp4` | First draft (10 s): head → Ti package → ribbons → 8 combs × 8 shanks → one site |
| `previews/` | Check frames taken from the renders |

## Re-render
```bash
pip install pyvista imageio imageio-ffmpeg
python3 neurotact_loop.py --draft                  # 720p, 32 s
python3 neurotact_loop.py                          # 1080p, 60 s
python3 neurotact_loop.py --draft --frames 3,10,20 # a few PNG frames only
```
Run from a normal terminal (PyVista needs OpenGL).

## Settings (top of the scripts)
- `PITCH = 0.8`: shank pitch → still shows the 8 × 8 square at 800 µm. **To update once C1 is settled** (LSE1 proposal: 4 × 16 at 400 µm strip).
- `INCLUDE_M1` (flythrough): show the M1 side (C2; resolved "yes" on Heliya's branch, D-024).
- `STAGES` / `KEYS` (loop): the 8 steps and the camera path.

## Out of date / assumptions
- On-screen data rates (~3 kb/s out, ~24 kb/s in, "relay computer") follow D-008, which D-016
  (Heliya's branch) replaces: ~13 kb/s, touch analysis on a robot-side computer. To update.
- The data channel through the skin is drawn as a generic wireless link (D-011 only describes the 13.56 MHz power coil).
- Positions of package, coil, robot computer, robot and ball are illustrative; shank and Utah sizes from `DECISIONS.md`.
- Stimulated sites: 2 deep sites of the 4 central shanks of each comb, combs 1–4 = thumb, 5–8 = index (illustration).
