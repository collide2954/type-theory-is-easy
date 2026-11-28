# Figures

Every figure in `src/images` comes from a small Python file here, one per chapter.
`sketch.py` is the pen: it draws slightly bowed, doubled strokes with jittered ends, so lines look inked
by hand. The wobble is seeded from the figure's name, so rebuilding gives the same drawing every time.

```bash
python tools/figures/build.py                 # redraw everything
python tools/figures/build.py ch07-paths-...  # or just the named figures
```

No third-party packages are needed. The build prints a warning if any label runs off the page.
To change a figure, edit its function and rebuild; don't hand-edit the SVG output.
