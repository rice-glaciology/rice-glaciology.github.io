# Neural Radar Fields — explainer video

A ~3.5-minute explainer in the 3Blue1Brown style (built with [Manim Community](https://www.manim.community/)) for
A. Hoffman & J. Paden, *Mapping 3D englacial structure using Neural Radiance Fields* (draft).

- `neural_radar_fields.mp4` — rendered video, 1080p30, with on-screen captions (no audio track yet)
- `neural_radar_fields.py` — the eight scenes
- `narration.md` — voice-over script, scene by scene, matching the captions
- `render.sh` — renders every scene and stitches the final mp4

## Scenes

| # | Scene | What it shows |
|---|-------|---------------|
| 1 | `S01Title` | Why the bed matters; sounder vs. swath radar |
| 2 | `S02Array` | Equal-range left/right ambiguity; array phase steps; steering vector a(θ) |
| 3 | `S03Pipeline` | MUSIC/MVDR direction-of-arrival image, tracking, and the gap off nadir |
| 4 | `S04Ghost` | Alternating steering error → ghost λ/4d away in sin θ (computed beam pattern) |
| 5 | `S05NeuralField` | Coarse-to-fine Fourier features; network → physical forward model → likelihood |
| 6 | `S06Uncertainty` | Three seeds, median & spread, σ ∝ SNR^(−1/2), conditional realisations |
| 7 | `S07Results` | Synthetic accuracy, crossing-line RMS, repeat passes, cross-track resolution |
| 8 | `S08Takeaways` | Conclusions |

## Rendering

```bash
pip install manim          # needs cairo/pango dev libraries
sudo apt-get install texlive-latex-extra texlive-fonts-recommended dvisvgm ffmpeg
./render.sh
```

Quick preview of one scene: `manim -pql neural_radar_fields.py S04Ghost`.

Numbers on screen are taken from the draft's abstract and results; update `S07Results` if they change.
The direction-of-arrival image, bed profiles and seed curves are illustrative, not real data. The ghost
beam pattern is computed from a 16-element array with d = 0.117 m and λ ≈ 0.42 m.
