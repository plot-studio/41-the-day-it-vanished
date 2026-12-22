# 04 · Render and verify

Renders the clean and social versions and verifies the final file.

Use this after prompt 03. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Render and verify the approved film.

1. Render at full resolution with the approved seeds and frame schedule: [SIZE, for example 1080×1920] at 30 fps, H.264, yuv420p, with stereo AAC if there's a soundtrack. Add colour metadata and faststart.

2. Export a clean master without text and a social version. Add captions only if they clearly improve the film; keep them short and away from the key visuals.

3. Make a poster and a contact sheet from the actual export, not from separate renders.

4. Decode the whole file with ffmpeg and check frame count, duration, frame timing, audio loudness and peak, aspect ratio and file integrity. View frames across the film, the first and last frames and every transition. Fix real problems and re-render the affected frames.

5. If I give you a file size limit, make a separate smaller version and check its actual size: [SIZE LIMIT, or "none"]. Keep the high-quality master.

Deliver both films, any smaller version, the poster, the contact sheet, credits for every reference and source, the list of what is physically modeled and what is artistic, and known limitations. Report the measured render time and the total production time separately, and list any paid API or asset costs.
````
