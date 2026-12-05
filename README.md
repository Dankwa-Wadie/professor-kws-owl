# Professor KWS — demo video and owl tutorial

Source files for the Lecture with KWS demo video and the "Build this owl from scratch" tutorial series (Blender + GIMP).

## Watch on YouTube

- ▶ **Full course** (32 min, one video): https://www.youtube.com/watch?v=wkA24SjljFc
- 📺 **Tutorial playlist** (9 parts): https://www.youtube.com/playlist?list=PLSnfnQ3xCUqQ

## Previews

🎬 **Download the videos** (full 32-min course + teasers): [Releases → v1.0](https://github.com/Dankwa-Wadie/professor-kws-owl/releases/tag/v1.0)

**Teaser (16:9)** for the full 32-minute, 8-part tutorial

![Teaser](docs/gifs/teaser.gif)

| Shorts (9:16) | Instagram / Facebook (4:5) |
|---|---|
| <img src="docs/gifs/teaser_shorts.gif" width="270"> | <img src="docs/gifs/teaser_4x5.gif" width="360"> |

**Ending scene**

![Ending](docs/gifs/ending.gif)

## Contents

| Folder | What's in it |
|---|---|
| `owl3d/owl_*.blend` | The original shot files: `owl_kws` (model), `owl_swoop`, `owl_close`, `owl_cut` |
| `owl3d/ref/`, `owl3d/cut/` | Painted owl cards and the cut-shot images |
| `owl3d/tutorial_files/` | Practice `.blend` files for every tutorial part, plus the images they use |
| `owl3d/tutorial_tools/` | Scripts that recorded the tutorial: `epN.py` per part, `record_ep.sh` / `record_gimp*.sh`, `mux_*.py`, voice-over lines |
| `owl3d/index.html`, `owl.js` | The web (three.js) owl |
| `brag-output/` | Composition and mix scripts for the demo video |
| `assets/` | Lecture notes PDF, app screenshots, demo voice-over |

Rendered videos (`owl3d/out/`) are not in git; they're too large. Re-render the shots with `blender -b <file>.blend -a`.

## License

- **Code** (scripts, `.py`, `.sh`, `.js`, `.html`): MIT. See [LICENSE](LICENSE).
- **Owl art, brand and media** (images, `.blend` files, audio, video, GIFs): all rights reserved. See [LICENSE-ASSETS.md](LICENSE-ASSETS.md). You're welcome to follow the tutorial with the practice files, but please don't reuse Professor KWS in your own projects.
- **Third-party:** `owl3d/three.module.js` and `owl3d/three.core.js` are [three.js](https://github.com/mrdoob/three.js), Copyright © 2010-2026 three.js authors, MIT licence. They are not covered by this repository's copyright.
