# Cinematic Nightmares — 3D Horror Animation

A free workflow for directing original horror shorts with a coding agent: one handheld take in a familiar place, a creature glimpsed through mist, and synchronized sound, rendered entirely by code.

By Marina (@itsmarinasid). Version 1.0, December 2026.

## How it works

You choose a place, the thing in it that moves when it shouldn't, and how the creature reacts to being watched. Your coding agent builds the set and the creature in code, animates them with a late, hesitant phone camera, lights and renders every frame locally, synthesizes the sound on the same clock as the picture, and checks the finished film.

There are two ways to run it:

1. **Master prompt** (`MASTER_PROMPT.md`): one prompt for the whole film.
2. **Five-step workflow** (`universal-prompts/`): one prompt per stage, in the same project.

`INSTALL_PROMPT.md` sets up the software first.

## Contents

```
START_HERE.md                         one-minute overview
INSTALL_PROMPT.md                     checks and sets up the software
MASTER_PROMPT.md                      the whole workflow in one prompt
universal-prompts/                    the same workflow as five step-by-step prompts
  01_concept_scene.md
  02_creature_materials.md
  03_animation_camera.md
  04_atmosphere_sound.md
  05_render_export.md
examples/the-fog-has-legs/
  poster.webp                         a frame from the demo film
  PRODUCTION_NOTES.md                 measured times, checks and limits
  source/                             the film's complete source and guide
CREDITS.md                            sources and inspiration
LICENSE                               MIT
```

## The demo film

**The Fog Has Legs**: 20 seconds, 1080 × 1920 at 30 fps, H.264 with stereo AAC. Made with GPT-6.3 Astra in Codex in 41 min 42 s of measured production time over two sessions, a first version and a refinement, with $0 in video-generation credits. At an empty railway station just before sunrise, one of the uprights in the fog bends. The picture is rendered with Metal from C++ and Objective-C++ code that builds the station and the creature, and the sound is synthesized in C++. Details are in `examples/the-fog-has-legs/PRODUCTION_NOTES.md`.

## What's tested and what isn't

| | Status |
| --- | --- |
| **The Fog Has Legs** | Finished film; its source is in `examples/the-fog-has-legs/source`. |
| **Rebuilding the demo from `source/`** | Tested on an Apple silicon Mac from the extracted download. `python3 film.py` took 6 min 10 s and passed the film's own checks. The full-quality film came out identical to the original, picture and sound. The smaller copy is compressed again on each export, so its file differs slightly. Needs a Mac with a Metal GPU; not tested on other Macs. |
| **Install, master and step prompts** | Edited from the prompts written with the demo so they work for other places and creatures. Not run end to end for another film yet. |
| **Windows or Linux** | Not tested. The example's renderer uses Apple's Metal, so it won't run there; the prompts ask your agent to use a local 3D renderer your computer has. |

## What's not included

- No reference videos. See `CREDITS.md`.
- No rendered films. `python3 film.py` in `examples/the-fog-has-legs/source` rebuilds the film on a Mac with Metal.
