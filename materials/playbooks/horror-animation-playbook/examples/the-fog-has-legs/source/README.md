# The Fog Has Legs

A 20-second, single-take encounter at a railway station just before sunrise. One of the structures in the fog bends. By the time the phone tilts up, the creature has turned toward the observer.

The source builds the entire scene, animation, sound and exports on a Mac. No reference footage, downloads or generation service are needed at render time.

## Quick start

1. Set up the tools with `INSTALL_PROMPT.md` at the top of the download, or follow [the guide](GUIDE.md). Allow at least 6 GB of free space for the default render.
2. Open Terminal in the folder that contains `film.py`.
3. Run `python3 film.py check` for ten test frames, then `python3 film.py preview` for the motion and sound draft.
4. Run `python3 film.py` to render and export the film. The command replaces files with the same names in this copy, so keep earlier takes elsewhere.
5. Run `python3 review.py` for audio levels and timeline sheets.

The film is `deliverables/The-Fog-Has-Legs.mp4`, with a smaller copy ending in `-Web.mp4`, two WebP stills and a contact sheet.

For a new film, use `MASTER_PROMPT.md` or `universal-prompts/` at the top of the download.
