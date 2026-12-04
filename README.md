# Professor KWS — demo video and owl tutorial

Source files for the Lecture with KWS demo video and the "Build this owl from scratch" tutorial series (Blender + GIMP).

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
