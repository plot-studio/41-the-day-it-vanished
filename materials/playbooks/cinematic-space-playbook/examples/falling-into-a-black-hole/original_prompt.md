# Falling Into a Black Hole: original prompt (sanitized)

**A historical example, not a template.** This is the prompt that produced the black hole film, sent once to GPT-6.3 Astra in Codex, with four local reference films in the project's `references` folder. It was written for this one video. For your own film, use `MASTER_PROMPT.md` or `universal-prompts/` instead.

This is a sanitized version of the original production prompt. Private and project-specific details have been removed. The animation instructions remain intact.

````text
# Task: Create a cinematic space animation entirely with code

## Project directory

[PROJECT_DIRECTORY]

Create and keep all work inside this directory.

## Objective

Create an original, visually stunning, cinematic short-form space animation entirely through code.

Topic:

“Falling Into a Black Hole”

This should feel like a premium CGI science short: dramatic, immersive, beautiful, and immediately attention-grabbing.

The final result should look so strong that a viewer could easily assume it came from a professional VFX or space animation studio.

Do not use AI video generation services or paid video generation APIs.
The animation must be created through code, procedural techniques, simulation, rendering, compositing, and reproducible workflow.

## Creative direction

The video should depict an immersive cinematic journey toward and into a black hole.

Suggested progression:
1. Open with a breathtaking deep-space scene.
2. Reveal a massive black hole with an accretion disk.
3. Move the camera closer with increasing scale and tension.
4. Show gravitational lensing and light distortion.
5. Show what happens as the viewer approaches the event horizon.
6. Transition into a surreal but scientifically inspired interior visual sequence.
7. End with a powerful final visual moment.

This is inspiration, not a rigid storyboard.
Improve the structure if you find a more visually impressive and coherent approach.

## Style goals

Aim for:
- cinematic realism
- dramatic scale
- rich lighting
- photorealistic or near-photorealistic rendering
- physically inspired space visuals
- beautiful procedural effects
- smooth, intentional camera motion
- strong sense of awe
- first-second hook
- visually satisfying progression every 2–4 seconds

Avoid:
- cartoonish planets
- flat motion-graphics look
- cheap stock-space look
- simplistic glowing blobs
- overly generic sci-fi HUD clutter
- cheesy typography
- primitive particle spam
- anything that feels like a quick demo instead of a finished piece

## Scientific direction

The animation should be science-inspired, but cinematic.

Use credible references for:
- black hole appearance
- accretion disk
- gravitational lensing
- event horizon
- spacetime distortion

You may take limited artistic liberties for visual impact, but do not present obviously false concepts as factual explanation.

If you include text or captions, distinguish explanatory simplifications from strict physics.

## Phase 1 — Research and visual planning

Research and study:
- cinematic black hole depictions
- gravitational lensing references
- accretion disk behavior
- high-quality space rendering techniques
- procedural space scene generation
- deep-space lighting and color treatment

If reference videos or images already exist in:
[PROJECT_DIRECTORY]/references/

inspect them carefully and use them as style references.

If the references folder is empty, proceed using high-quality public scientific and cinematic references, and document what you used.

Build a concise style bible:
- visual treatment
- color palette
- composition
- camera language
- effects
- pacing
- what creates the “wow” feeling
- what must remain consistent through the animation

## Phase 2 — Technical approach

Inspect the local environment and choose the best available stack for visual quality.

Possible approaches may include:
- Blender with Python scripting
- procedural geometry
- shader-based rendering
- volumetric effects
- particle systems
- compositing
- FFmpeg for encoding
- any other suitable local rendering tools

Choose the approach that maximizes visual quality, reproducibility, and realism.

Do not choose a lower-quality path just because it is faster if a significantly better-looking path is realistically achievable.

## Phase 3 — Build the animation

Create the actual animation.

Do not stop at planning or storyboarding.

Implement:
- the scene setup
- black hole and accretion disk visuals
- stars / nebula / deep-space environment
- lighting
- lensing / distortion effects
- camera path
- timing
- transitions
- optional sound design if feasible
- final rendering pipeline

The viewer should feel like they are traveling into something enormous, dangerous, and beautiful.

## Video specification

- vertical 9:16
- resolution: 1080 × 1920
- frame rate: 30 FPS
- duration: approximately 20–35 seconds
- format: MP4 (H.264)
- suitable for X, TikTok, Instagram Reels, and YouTube Shorts
- no watermarks
- no stock footage in final output
- no paid video-generation credits
- strong opening frame within the first second

Create:
- output/final_clean.mp4
- output/final_social.mp4

The clean version should have no captions.
The social version may include very minimal on-screen captions only if they materially improve retention.

If captions are used:
- keep them short
- avoid clutter
- do not reduce cinematic quality
- do not cover the most important visuals

## Phase 4 — Visual QA and refinement

Do not consider the task complete after the first render.

Render previews first.
Inspect the actual output visually.
Extract frames and contact sheets.
Identify weaknesses and fix them.

Evaluate:
- realism
- scale
- lighting
- motion quality
- smoothness
- composition
- wow effect
- visual clarity
- whether the opening is strong enough
- whether the ending feels memorable

Perform at least 3 meaningful refinement rounds unless the first version is already demonstrably excellent.

If something looks weak, generic, flat, cheesy, or obviously artificial, improve it.

## Phase 5 — Deliverables and documentation

Produce:
- final_clean.mp4
- final_social.mp4
- preview.jpg
- contact_sheet.jpg
- the full source code
- render instructions
- style bible
- technical notes
- asset/source notes
- a short summary of what was created and how

## Important output requirement

This should not feel like “AI made a space clip.”
It should feel like:
“wait… this was generated with code?”

The main goal is to create a cinematic black hole video with strong visual impact.

Start now.
Inspect available references first, then proceed through implementation, preview renders, refinement, and final delivery until the final MP4 files are ready.
````
