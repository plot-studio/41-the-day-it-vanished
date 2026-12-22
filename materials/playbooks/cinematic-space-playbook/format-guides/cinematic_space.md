# Cinematic space: format guide

Creative and technical notes for short, vertical space films rendered with code. They come from making one film, *Falling Into a Black Hole*. The ideas for other subjects below are suggestions, not tested renderers.

## Make the first frame a payoff

Begin with a recognisable, extraordinary shape rather than a long flight through empty space. Use a coherent palette, separation between foreground and background, changing scale and camera moves with a purpose. Leave enough dark space for a clear silhouette. Prefer one continuous visual idea to unrelated shots, and give the viewer something new every few seconds.

## How the black hole film is structured

- **0–6 s:** a copper and white disk against a midnight-blue sky; lensed starlight gives the first reveal.
- **6–12 s:** approach the plasma, bank the camera and reveal its uneven brightness.
- **12–18 s:** the rim grows beyond the frame; the palette shifts from amber toward silver.
- **18–24 s:** a shrinking aperture and cold filaments, ending on a point of light. This imagined crossing is artistic.

## How its renderer works

`src/light.metal` builds a seeded sky and plasma maps, integrates light paths around a non-rotating black hole with fourth-order Runge–Kutta, samples the scene and applies multiscale bloom and tone grading. `src/orbit.mm` creates the Metal compute pipelines, schedules frames and takes 24 samples per pixel in the final render. `src/score.cpp` synthesizes the score from harmonic voices, noise, glass-like tones and reverb. Python drives the renders, the FFmpeg exports and the checks.

The ray calculation stays outside the event horizon. Everything shown as the camera crosses it is a visual metaphor, not a simulation.

## Adapting it to other subjects

- **A star forming:** volumetric emission and density gradients.
- **Two galaxies colliding:** particle density and tidal structures, with an artistic timescale.
- **A planetary flyby:** terrain, atmosphere, shadows and parallax.

None of these are included or tested. A black hole shader alone is not a general CGI engine: expect to build a new renderer for a different subject.

## Avoid

Flat glowing rings, crushed shadows, arbitrary particles, too much bloom, slow starts, jitter, cartoonish planets, cluttered sci-fi HUDs, scientific captions you can't source, and claims about the inside of an event horizon that the renderer doesn't model.
