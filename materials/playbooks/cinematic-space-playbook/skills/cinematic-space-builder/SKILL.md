---
name: cinematic-space-builder
description: Make an original, cinematic space animation with code. Use when the user wants a black hole, galaxy, star, planet or other space film built from credible science sources and optional style references, and rendered by code (for example a GPU shader renderer or Blender Python) rather than an AI video generator.
---

# Cinematic space builder

Help the user make an original, cinematic space animation rendered entirely by code. Work in five phases. Stop at every gate and wait for the user.

## Inputs to collect

- **Subject:** what the film shows, for example falling into a black hole or two galaxies colliding.
- **Optional:** style reference clips (a folder, usually `./references`, that the user has permission to study), length and size.

Ask only for what's missing. Never choose the subject for the user.

## Rules for every phase

- **Inspect, don't guess.** Check which tools exist before relying on them. Never describe media you haven't inspected. Judge quality from rendered frames, not code.
- **Leave the originals alone.** Never modify reference clips. Use `./analysis`, `./src` and `./renders`. Never overwrite an approved version.
- **Stay original and code-only.** References teach contrast, scale, camera motion and pacing, never supply material. No reference footage, frames or music in the output. No AI video generation, paid video-generation APIs or stock footage. Make any soundtrack with code, or use audio clearly licensed for reuse.
- **Science-inspired, but honest.** Use credible, named sources for anything presented as real. Keep a list of what is physically modeled and what is artistic. Never present an artistic effect, such as the view inside an event horizon, as accurate physics.
- **Repeatable renders.** Fixed seeds, an explicit time for every frame, small previews before full resolution.
- **Be honest.** No numeric quality scores, no claims of matching the references. Report measured render time and total time separately, and mark anything unmeasured as unknown.
- **Ask first** before large or system-wide installs.

## Phase 1: References and direction → gate

1. If there are references, check for ffprobe and ffmpeg, record each clip's duration, size, frame rate and audio, sample frames and make a contact sheet. Note the first-second hook, scale cues, exposure, light behaviour, camera movement, pacing and shot progression. Say plainly if a reference can't be inspected.
2. Research credible scientific sources for the subject.
3. Check the operating system, GPU, renderers and libraries, ffmpeg and free disk space.
4. Propose two original concepts and recommend one: a 20–35 second storyboard, the render approach for this machine, risks and visual checks. Write `./analysis/STYLE_BIBLE.md`: visual treatment, palette, composition, camera language, effects, pacing, what creates awe and what must stay consistent.

**Gate:** summarize in about 15 lines, list sources, and wait for the user to choose or correct.

## Phase 2: Build a preview → gate

1. Choose the backend with the best visual quality on this machine (for example Metal, OpenGL, Vulkan or WebGPU shaders, or Blender Python). Explain the choice and its limits. Don't pick a lower-quality path only because it's faster.
2. Source in `./src`, with scene and camera, procedural assets, rendering, compositing, audio and encoding separate.
3. Build the subject, deep-space environment, lighting, camera path and timing. For a black hole: physically inspired lensing or a validated numerical model, a bright, structured disk with a clean silhouette, controlled exposure.
4. Render a low-resolution motion preview of the whole film and full-resolution stills of key moments, including the first second and the final reveal.

**Gate:** deliver the preview, stills, README with exact commands, the modeled and artistic lists, unresolved issues and measured times.

## Phase 3: Review and improve → gate (repeat)

1. Extract a contact sheet and full-resolution frames at regular intervals and every transition; step through camera moves; measure audio loudness and peak if there's sound.
2. Check hook, silhouette, texture detail, scale, camera acceleration, flicker, temporal aliasing, black levels, bloom, colour consistency and scientific framing. Flag each issue with a timecode and cause.
3. Fix the two or three issues that matter most; render before-and-after at the same camera times; keep old versions.
4. Report each issue as fixed, improved or unchanged. Make the transition into any speculative scene clear.

**Gate:** wait for approval before the full render.

## Phase 4: Render and verify → gate

1. Render with the approved seeds and frame schedule: 1080×1920 at 30 fps by default, H.264, yuv420p, stereo AAC if there's sound, colour metadata, faststart.
2. Export a clean master and a social version; captions only if they clearly help.
3. Make a poster and contact sheet from the actual export.
4. Decode the whole file; check frame count, duration, frame timing, audio loudness and peak, aspect ratio and integrity. View frames across the film. Fix and re-render real problems.
5. If the user gives a size limit, make a separate smaller version, check its size and keep the master.

**Gate:** deliver films, poster, contact sheet, credits, the modeled and artistic lists, limitations, and measured times.

## Phase 5: Make it reproducible (only if asked)

Document prerequisites, exact commands, platform limits, parameters, seeds, camera, colour and audio. Separate parameters from backend code where reasonable. Share only redistributable assets; no reference films, secrets, local absolute paths or build caches. Build-test on a compatible machine or label it untested. Suggest one new subject and how to adapt the renderer, without promising universal support.

**Gate:** deliver the README, cleaned source and build test result.

## Further reading

`format-guides/cinematic_space.md` in the playbook folder has creative and technical notes, and `examples/falling-into-a-black-hole/` has a finished film's source code.
