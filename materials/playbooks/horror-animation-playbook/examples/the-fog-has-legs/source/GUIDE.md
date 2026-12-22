# The Fog Has Legs: the guide

At an empty station, a distant upright bends behind the wires. A foot clears the platform. The phone follows it toward the sky. For half a second, the creature almost stops. Then its underside turns toward the lens.

This guide shows how to render that shot and use the project to tell a different story. All geometry, materials, motion, lamps, mist and sound are generated in code. Your coding agent can edit the files with you, using `MASTER_PROMPT.md` or the five prompts in `universal-prompts/` at the top of the download. The renderer itself works offline.

## What comes out

| File in deliverables | Use |
|---|---|
| The-Fog-Has-Legs.mp4 | The full-quality film |
| The-Fog-Has-Legs-Web.mp4 | A smaller copy, under 24 MiB |
| thumbnail.webp | The creature framed by the wires at 11.6 seconds |
| preview.webp | An early movement at 1.8 seconds, for a video player's poster |
| contact-sheet.jpg | Twelve moments across the finished shot |

The movies are 20 seconds long. Each contains 600 vertical 1080 × 1920 pictures at 30 frames per second. The MP4s use H.264, yuv420p, 48 kHz stereo AAC and faststart for web playback.

## Install once

Use macOS with an accessible Metal GPU. It was tested on Apple silicon. Allow at least 6 GB of free disk space for a full 20-second render, preferably 8 GB if you also keep drafts. The included renderer requires Apple's frameworks, so it doesn't run on Windows or Linux. There you can edit these files, play the movies, and use the prompts at the top of the download with a different local rendering engine. That route hasn't been tested yet.

In Terminal, type `cd ` with a trailing space, drag the folder containing `film.py` into the window and press Return. To delegate installation, paste `INSTALL_PROMPT.md` from the top of the download into your coding agent.

For manual setup, check the following commands.

```sh
xcrun --find clang++
xcrun --show-sdk-path
python3 --version
ffmpeg -version
ffprobe -version
cwebp -version
```

If the Apple tools are missing, run `xcode-select --install` and complete the installer. Use Python 3.9 or newer. If you already have [Homebrew](https://brew.sh/), install any missing formulae from this command.

```sh
brew install python ffmpeg webp
```

FFmpeg needs libx264 and AAC. VideoToolbox speeds up the high-quality encode when it's available. Python uses its standard library. The complete checklist is in [dependencies.txt](dependencies.txt).

## First run

Run one command at a time from the project folder. Each replaces its own generated outputs, so keep older takes in their own directories.

```sh
python3 film.py check
python3 film.py preview
python3 film.py
```

**Check** compiles the C++ and Objective-C++ programs, runs the Metal shader, writes ten poses to `build/tests.jpg` and creates an audio buffer. Look for the numeral on the left pole, a continuous wire silhouette and distinct highlights around the dark opening.

**Preview** writes a 432 × 768 draft at 10 fps with sound to `build/motion.mp4`. Watch muted first. By two seconds, the bend should be unmistakable. Listen again for the ground impact and the sudden hush near 17 seconds.

**Full run** renders every frame with eight samples at different times and pixel locations, synthesizes the stereo mix, makes the MP4s and extracts the stills. It checks each stream and decodes the outputs. The picture buffer is about 5 GB. The terminal prints the current frame and running average time.

**New to this?** Start with the working film. Change one thing, such as a camera cue, run the preview again and compare the same moment before and after.

## Direct the shot

| Story time | What changes | What to check |
|---|---|---|
| 0–2 s | The first knee shifts sideways while the foot rises. The phone waits. | The lamp and gantry stay legible as the leg moves behind them. |
| 2–8.3 s | A slow pan follows the weight transfer. The foot plants at 8.26 s. | The stationary foot holds its place against the far fence. |
| 8.3–13.2 s | The phone dips. A lamp briefly loses power, then cables and debris respond. Another leg lands. | The shock travels through the surroundings in stages. |
| 13.2–16.8 s | A backward step and a fast tilt follow the near crossing. | The bulb returns at the lower edge and flickers on its own circuit. |
| 16.8–18 s | The body slows, the hand steadies and the sound drops away. | Hanging tissue keeps moving. |
| 18–20 s | The mouth turns toward the phone and different sections peel open. | Cold edge light outlines the rim. Cut during the opening. |

## How the scene works

### A familiar station before sunrise

`src/station.hpp` builds the original platforms, benches, wet slabs, signs, shelter, rails, trees, sleepers and ballast. World coordinates are metres. +X crosses the tracks, +Y is height and +Z runs along the platform. The ground under the phone is at zero.

The seed 211 controls small variations in the station. Change it for a new distribution of leaves and stones. To rename the stop, edit Merewick in `src/render.mm`. Move a position in `lampSites` to move both a fixture and its pool of light. Keep all nine entries unless you also update the related loops and frame data.

### Blue-hour lighting, mist and reflections

`src/look.metal` shades the scene with a cold sky, softer light near the horizon and a brighter patch behind the high silhouette. Warm lamps have distance falloff, a downward pool, a scattered volume and a small halo. Surface orientation changes how much light a post or rail receives. The final tone curve retains shadow detail and limits bright bulbs.

The function `mist` samples ten positions from the phone to the surface. A slow upper current, a drifting low bank above the tracks and a denser distant layer attenuate different parts of the body. The near opening loses its veil as it approaches. Try changing the low-bank multiplier from 0.117 to 0.085 to show more ballast. Alter the `gap` contribution in `sky` to separate the dark mantle from the sky. Keep a dark pole in view as a contrast reference.

A second camera reflected across the platform plane supplies the puddles. Surface noise breaks up the image and `waves` adds expanding disturbances. A screen-space depth comparison darkens nearby creases. The shadows of the body and passing limbs are soft analytic approximations. Check the actual 3D view after changes to the light.

### An organism that notices the viewer

In `src/organism.hpp`, `gait` lists six legs. Each row holds resting foot, landing target, hip attachment, lift start, landing time, lift height, bend direction and thickness. Increase the first lift from 7.45 to 8.5 for a higher step. The extra first-knee movement is in `walker`. Keep its target outside the rails.

`cord` carries curved cross sections along each limb. `shell` describes the ribbed mantle and throat. Local pulses alter the radii and folds. The shader combines skin coordinates, broad patches, directional grooves and pores to vary reflected highlights as the surface bends.

`attention` slows body travel without stopping the loose filaments. The `notice` blend rotates the local axis toward the observer. The aperture has an angular delay and contracting lip, and the inner combs follow at different times. Try reducing `twist` from 0.162 to 0.09 radians. Review the last two seconds in motion. A strong turn can read as a spin.

### A phone and nearby objects reacting to weight

The rows of `cues` in `src/camera.hpp` contain seconds, horizontal pan, upward tilt, roll, vertical field of view and exposure multiplier. Angles use degrees. The `drag`, `dip` and `brace` terms control hesitation, the step and the moment of stillness. Try reducing the dip or the wrist roll before adding shake.

In `look.metal`, the WIRE vertices vibrate least at their supports. Selected LEAF vertices share a pivot and lift together. Small fixture vibrations arrive later. `debris` in `camera.hpp` releases short bursts of fine particles. The near lamps dip at 16.16 and 16.34 seconds. The opposite platform has its own timing. Change the matching electrical ticks in `src/sound.cpp` if you move the flicker.

### Original sound

`src/sound.cpp` generates seeded noise, resonators, short echoes and oscillators. The stereo field places a fixture near the observer and moves air across the screen as the leg passes. The functions `strike` and `mantle` control pressure and tissue sounds. Additional bands model cable strain, a shoe scuff and staggered membrane creaks. The mix drops to about 7 percent amplitude for part of the pause before recovering. Keep the short ramp at the cut to avoid a click.

## Change the duration

```sh
python3 film.py preview --seconds 18
python3 film.py --seconds 18 --samples 4
```

Choose 15–22 whole seconds. The entire 20-second story clock maps to the new duration, including impact times, audio envelopes and poster choices. The camera still records 30 fps. Choose 1, 2, 4 or 8 samples. Eight is the standard quality setting.

## Test one frame and estimate time

After the check command, render frame 348 at the default duration.

```sh
./build/render 1080 600 8 348 1 > build/pose.rgba
ffmpeg -y -f rawvideo -pixel_format rgba -video_size 1080x1920 -i build/pose.rgba -frames:v 1 build/pose.png
```

Render 12 samples of the timeline by changing `348 1` to `0 12 54`. Multiply the reported average seconds per frame by 600. The estimate excludes encoding. Sustained heat and other applications can slow a laptop.

## Check and export

If you only need fresh picture frames, run `python3 film.py render`. After a sound or export change, run `python3 film.py export` while the matching `build/film.rgba` still exists. Use the same duration. Changes to scene, fog, camera or movement need a new render.

```sh
python3 film.py verify
python3 review.py
```

The first command checks duration, stream formats, faststart, size and complete decoding. The second reports audio levels near the cues and writes every frame to timeline sheets in `build/review`. Pass the same `--seconds` to both if you changed the duration. Check the finished film at phone size and inspect stills at full resolution.

For a motion edit, this optional check samples the leg meshes against the supplied station at four-frame intervals. It assumes the original track dimensions and omits the small wire vibrations. A missing overlap is not a guarantee of clearance between samples.

```sh
clang++ -std=c++17 -O3 src/clearance.cpp -o build/check-poses
./build/check-poses
```

## Troubleshooting and FAQ

**The renderer cannot find a Metal device.** Run it in a normal Terminal window on the Mac itself. A sandbox, virtual machine or remote session can hide the GPU.

**An encoder is missing.** Confirm FFmpeg has libx264 and AAC. Use `SOFTWARE_ONLY=1 python3 film.py export` to bypass VideoToolbox. Install the WebP command-line tools if cwebp is missing.

**The export says the frame count is wrong.** A stopped render can leave a short raw file. Render again with the intended duration. Never append a second run to it.

**Can I delete the build folder?** Once you have saved the outputs, you can regenerate the entire folder from source. The uncompressed frames take about 5 GB of it.

**Can I make a different creature or place?** Yes. A new one needs new modeling and movement in `src/organism.hpp` and `src/station.hpp`. The camera, light, mist and sound code can be adapted.

**Does it need any downloads?** No. The source is self-contained apart from the installed tools and system fonts. Different GPU, font and encoder versions may produce small differences.

**Can I use the source for my own film?** Yes. The source and guides use the MIT license in `LICENSE` at the top of the download. Keep the notice with shared code. See `CREDITS.md` for the fonts, tools and format inspiration.
