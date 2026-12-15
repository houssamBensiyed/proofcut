# The Sound of Vinyl

The [rendering guide](../../docs/cinema.md) includes installation and the exact music source. From the root, run `python -m studio reel examples/groove`. Add `--music build/out-there.ogg` for the demo mix. Output goes to `examples/groove/build/reel/reel.mp4`. This is a visual study with typography and music, without a voice track.

| Time | Edit |
| --- | --- |
| 0–10 s | [Turntable assembly](../../tools/designs/turntable.mjs), [two angles](shots/Play.camera.json), [lighting](shots/Play.lights.json) |
| 10–25 s | [Animation](../../studio/cinema/groove.py) with a rotating LP, schematic lateral groove and a matching output trace |
| 25–30 s | [Pullback](shots/Return.camera.json) through the same three-dimensional set |

The speed is 100/3 rpm, so one revolution takes 60 ÷ (100/3) = 1.8 seconds. Rotations are sampled from elapsed time. The groove diagram shows a simplified lateral mono recording with exaggerated displacement. The signal shape illustrates the transfer of motion. The record artwork, turntable and track are illustrative.
