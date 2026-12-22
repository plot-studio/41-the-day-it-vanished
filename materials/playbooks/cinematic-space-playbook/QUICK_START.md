# Quick start

1. **Pick one visual question.** What would a black hole look like up close? How would two galaxies collide? How does a star form? Decide the length (20–35 seconds works well) and the shape (vertical 9:16 for phones).
2. **Collect references, if you want them.** Put 3–5 clips or stills you're allowed to study in `references/`. They're for studying contrast, scale, camera motion and pacing, never for reuse. Without references, the agent works from scientific sources alone.
3. **Open your coding agent in the project folder.** The first step checks your GPU, operating system, FFmpeg and renderers before anything is built.
4. **Approve in order.** Approve the concept, then the preview, then the full render. Never render hundreds of full-resolution frames before checking representative frames and the timing.
5. **Check the real video.** At the end you get a clean master, a social version, a poster, a contact sheet, the source and the credits. The agent decodes and inspects the actual file, and reports render time separately from total time.

## Rebuild the demo film

On a Mac with a Metal GPU, Xcode command-line tools, Python 3 and FFmpeg, follow `examples/falling-into-a-black-hole/source/README.md`. Run `sh render.sh preview` first for a quick motion test, then `sh render.sh full`. No Python packages, downloads or reference clips are needed.

## On Windows or Linux

The demo's renderer uses Apple's Metal, so it won't run as it is. The prompts still work: your agent builds an original pipeline with a backend your computer has, such as Blender with Python, OpenGL, Vulkan or WebGPU. Check a short preview before the full render. Quality and speed depend on your hardware.
