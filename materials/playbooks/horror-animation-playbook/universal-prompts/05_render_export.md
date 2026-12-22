# 05 · Final render and export

Checks the film, renders every frame and exports the finished video.

Use this after prompt 04. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Finish my film in this project folder: check it, render it and export the final video.

Check the opening gesture, foot plants, mist, warm reflections, cable vibration, the step back and the last second. Inspect the brightness of dark areas, and fix distracting jumps or plastic-looking surfaces. Review one more low-resolution preview. Then time a few full-size frames and tell me the estimated render time.

Render every frame at 1080 × 1920 and 30 fps, with eight shutter samples per frame when practical. Export H.264, yuv420p, faststart, with 48 kHz stereo AAC: one full-quality film, one smaller copy that plays easily on a phone, a vertical thumbnail and a contact sheet of the timeline. In the example project, set the output name and still times in film.py and run python3 film.py --seconds [length], then python3 review.py --seconds [length].

Decode every finished file from start to finish. Inspect every timeline sheet, listen to the finished track, and check that impacts line up with the picture. If something is wrong, fix it at the source, render again and repeat the checks. Then show me the film, with its measured length, file sizes and render time, and any limitations.
````
