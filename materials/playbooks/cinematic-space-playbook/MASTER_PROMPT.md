# Master prompt

Runs the whole workflow and stops for your approval at each checkpoint.

Open your coding agent in your project folder. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
I want to make an original, cinematic space animation entirely with code. Work through the phases below in order. At every STOP, show me the result and wait for my approval before you continue. Never skip a STOP, even if you're confident.

INPUTS
- Subject: [SPACE SUBJECT, for example "falling into a black hole", "two galaxies colliding" or "a star being born"]
- Optional style references: [REFERENCE FOLDER, for example ./references, or "none"]
- Optional: length [DURATION, for example 20–35 seconds] and size [SIZE, for example 1080×1920]. If I left these blank, propose values that suit the subject.

RULES FOR THE WHOLE PROJECT
- Only describe what you have actually inspected. If you can't decode a clip, hear its audio or view frames, say so plainly and tell me what to install or provide instead. Judge results by looking at rendered frames, not by reading the code.
- References are for studying contrast, scale, camera motion and pacing. My film must be original: don't reuse their footage, frames, music, titles or recognisable signature shots. Don't modify my reference files.
- Every frame must be rendered by code you write: procedural techniques, simulation, rendering and compositing. Don't use AI video generation services, paid video-generation APIs or stock footage. Any soundtrack must also be made with code, or be clearly licensed for reuse.
- Science-inspired, but cinematic. Use credible sources for anything the film implies is real, and name them. You may take artistic liberties for visual impact, but keep a list of what is physically modeled and what is artistic. Never present an artistic effect, such as the view inside an event horizon, as accurate physics.
- Make renders repeatable: fixed seeds and an explicit time for every frame. Keep analysis in ./analysis, source in ./src and renders in ./renders. Never overwrite an approved version: make new files.
- Ask before installing anything large or system-wide.
- Don't give numeric quality scores and don't claim the result matches the references. Describe concrete differences instead.
- Report times you measured, with render time separate from total time. Mark anything you didn't measure as unknown.

PHASE 1. REFERENCES AND DIRECTION
1. If I gave references, check which tools can read video (for example ffprobe and ffmpeg). For each clip record duration, size, frame rate and audio, sample frames across it and make a contact sheet. Note what is actually visible: the first-second hook, scale cues, exposure, how light behaves, camera movement, pacing and shot progression. If you can't inspect a reference, say so.
2. Research credible scientific sources for the subject, for example a black hole's accretion disk and gravitational lensing, or how stars form.
3. Check the machine: operating system, GPU, rendering tools and libraries, ffmpeg and free disk space.
4. Propose two original concepts and recommend one, with a 20–35 second storyboard, the render approach for this machine, the main risks and the visual checks you'll use. Write a short style bible in ./analysis/STYLE_BIBLE.md: visual treatment, colour palette, composition, camera language, effects, pacing, what creates the feeling of awe and what must stay consistent.
STOP 1: summarize the concepts, the storyboard and the style bible in about 15 lines, list the sources, and ask me to choose or correct.

PHASE 2. BUILD A PREVIEW
1. Choose the backend that gives the best visual quality on this machine, for example a GPU shader renderer (Metal, OpenGL, Vulkan or WebGPU) or Blender with Python, and explain why and what it won't do well. Don't choose a lower-quality path only because it's faster.
2. Put the source in ./src, with scene and camera, procedural assets, rendering, compositing, audio and encoding kept separate so each is easy to change.
3. Build the scene: the main subject, the deep-space environment, lighting, camera path and timing. For a black hole, use physically inspired lensing or a validated numerical model, a bright, structured disk with a clean silhouette, and controlled exposure. For other subjects, choose a visual model that suits them.
4. Render a low-resolution motion preview of the whole film and full-resolution stills of key moments, including the first second and the final reveal.
STOP 2: deliver the preview, the stills, a README with the exact render commands, the physically modeled and artistic lists, an honest list of unresolved issues, and measured render times.

PHASE 3. REVIEW AND IMPROVE (repeat until I approve)
1. Extract a contact sheet and full-resolution frames from the latest render, at regular intervals and at every transition. Step through consecutive frames around each camera move. If there's sound, listen to it and measure its loudness and peak.
2. Check the hook, silhouette, texture detail, scale, camera acceleration, flicker, temporal aliasing, black levels, bloom, colour consistency and scientific framing. Look for anything flat, cartoonish, generic or obviously artificial. Flag each issue with a timecode and its cause.
3. Fix the two or three issues that change the result most, and render before-and-after versions at the same camera times. Keep previous versions.
4. Verify the same way and report each issue as fixed, improved or unchanged. Make the transition into any speculative scene clear.
STOP 3: deliver the new render, the before-and-after frames and the issue list. Repeat this phase with my notes until I approve the preview.

PHASE 4. RENDER AND VERIFY (only after I approve the preview)
1. Render the approved film at full resolution with the same seeds and frame schedule: 1080×1920 at 30 fps unless I chose otherwise, H.264, yuv420p, with stereo AAC if there's a soundtrack, colour metadata and faststart.
2. Export a clean master without text and a social version. Add captions only if they clearly improve the film; keep them short and away from the key visuals.
3. Make a poster and a contact sheet from the actual export.
4. Decode the whole file and check frame count, duration, frame timing, audio loudness and peak, aspect ratio and integrity. View frames across the film, the first and last frames and every transition. Fix real problems and re-render the affected frames.
5. If I give you a file size limit, make a separate smaller version, check its actual size and keep the master.
STOP 4: deliver both films, any smaller version, the poster, the contact sheet, credits for every reference and source, the physically modeled and artistic lists, known limitations, and render time and total time measured separately.

PHASE 5. OPTIONAL: MAKE IT REPRODUCIBLE (only if I ask)
Document the prerequisites, exact commands, platform limits, output paths, scene parameters, seeds, camera settings, colour and audio. Separate editable parameters from backend-specific code where reasonable. Include only assets you're allowed to share, and no reference films, secrets, local absolute paths or build caches. Run a clean build test on a compatible machine if one is available, otherwise label it untested. Suggest one new subject and explain how to adapt the renderer to it, without promising it works for every subject.
STOP 5: deliver the README, the cleaned source and the build test result.
````
