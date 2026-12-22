# Falling Into a Black Hole

A continuous 24-second descent, made entirely with code. A full render writes [the film](output/final_clean.mp4) and [a smaller social export](output/final_social.mp4); this download doesn't include them. Both are caption-free, 1080 × 1920 at 30 fps, H.264 with stereo AAC. The social mix is 1.25 dB louder.

[Poster](../poster.jpg) · [12-frame contact sheet](../contact_sheet.jpg) · [Production timing](TIMING.md)

### Rebuild

Use a Mac with Metal access, Xcode command-line tools, Python 3 and FFmpeg with libx264 and ffprobe. Tested on an Apple silicon Mac with FFmpeg 9.1. No Python packages or external assets are needed. It doesn't run on Windows or Linux without a port of the Metal renderer.

```sh
cd cinematic-space-playbook/examples/falling-into-a-black-hole/source
sh render.sh preview   # silent motion test in work/move_preview.mp4
sh render.sh full      # rebuilds and replaces both films and stills in output/
```

A full rebuild took about nine minutes on the Mac it was made on and reproduced the clean master bit for bit. It replaces anything already in `output/`. Each render adds a line to `work/times.jsonl`.

### Style bible

| Time | Image and sound |
| --- | --- |
| 0–6 s | Open on a diagonal of copper and white against midnight blue. Keep the shadow clean. A glass chime marks a star stretching into arcs at 2.8 s. |
| 6–12 s | Skim the plasma and bank toward the bright side. Accelerating bass pulses follow the narrowing gap. |
| 12–18 s | Let the rim fill the height of the frame. Turn back toward the sky as the amber drains into silver. |
| 18–24 s | Enclose the star field in a shrinking aperture. Draw the blue wisps inward, cut the score briefly, then leave one point of light. |

### How it works

[Metal](src/light.metal) integrates non-rotating black hole light paths with fourth-order Runge–Kutta. Rays share a lookup table, cross several gas layers and sample a seeded 8K sky. [The host](src/orbit.mm) takes 24 spatial and shutter samples per pixel. The finish uses multiscale bloom, film grain and a highlight roll-off. [The score](src/score.cpp) combines detuned harmonic voices, filtered noise, struck glass and an eight-line reverb.

The camera path, disk temperature and brightness are art-directed. The last act imagines a crossing. The calculation stays outside the horizon, and the contracting sky, blue filaments and final flash are a visual metaphor.

### Sources

All four reference films (not included) were sampled for framing and pacing. Goethe Universität informed the uneven disk brightness. The three melodysheep films informed the contrast, color changes and pauses. No reference frames, audio, stock assets or external code enter the render.

[NASA’s disk visualization](https://science.nasa.gov/svs/black-hole-accretion-disk-visualization/) and [Plunge](https://svs.gsfc.nasa.gov/14576/) informed the lensed gas and repeated sky images. [Bruneton](https://ebruneton.github.io/black_hole_shader/) informed ray precomputation, [James et al.](https://arxiv.org/abs/1502.03808) informed cinematic lensing, and [Levine and Luong](https://graphics.stanford.edu/~edluong/nebula/nebula.pdf) informed dust and emission.
