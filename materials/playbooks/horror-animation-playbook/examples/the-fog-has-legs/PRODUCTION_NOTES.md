# The Fog Has Legs: production notes

Measured figures for the finished film. It was made in two sessions with GPT-6.3 Astra in Codex: a first version, then a refinement of its light, mist, movement and sound.

## Time and cost

| Stage | Measured |
|---|---|
| First version | 24 min 15 s, from the first hardware check to the finished files |
| Refinement | 17 min 27 s, including a short interruption during the final review |
| **Total** | **41 min 42 s** |
| Final picture render | 290.2 s (4 min 50 s) for 600 frames, about 0.48 s per frame |
| Final encoding | 15.2 s for all exports |
| Video-generation and API costs | $0 |

The time to read the first brief isn't included. The final render is part of the refinement time.

## The film

- 600 frames at 1080 × 1920, 30 fps, 20 seconds. H.264, yuv420p, BT.709, with 48 kHz stereo AAC and faststart.
- About 607,000 triangles for the station and 405,500 for the creature in each sample, plus short bursts of debris.
- Eight shutter samples per frame: 4,800 rendered moments in total.
- Ten mist samples along each view ray, combining a high, slow current with faster mist over the tracks.
- Rendered on an Apple silicon Mac with C++17, Objective-C++, Metal and Core Text. Python runs the workflow; FFmpeg and cwebp write the files.

## What the refinement changed

- **Light and mist.** The first lighting test gave the distant opening a hard black edge. Keeping more veiling light at a distance restored depth, and a brighter patch of cloud separated the high silhouette from the sky.
- **Opening and weight.** The first leg starts lifting at 0.09 s, and a sideways knee shift comes before the phone's correction. After the landing at 8.26 s, cables and lamps vibrate, debris lifts and ripples disturb the reflections, each with its own delay.
- **Creature and observer.** Folds pulse and threads keep moving through the pause. The step back is followed by an urgent tilt, then the body slows, turns and opens in an uneven wave through the cut.
- **Sound.** Low resonance starts earlier, a shoe scuff marks the step back, and the mix drops around 17.1–17.55 s before the membrane creaks build.

## Checks on the finished film

- Every video and audio stream decoded without errors.
- The full frame sequence was reviewed on timeline sheets, and a reduced-size comparison found no two neighbouring frames identical.
- The mix measured −16.5 LUFS integrated and −2.1 dBTP.
- A sampled pose check found no overlaps between the legs and the tested station geometry. The closest estimated clearance to an overhead wire was 2.07 m.

## Limits

Mist and shadows are local approximations. Cable and particle movement is animated by hand, without structural or fluid simulation. The clearance test samples every fourth frame, so it can't rule out every collision. Fine threads and grain soften in the smaller copy. The renderer needs macOS with Metal.
