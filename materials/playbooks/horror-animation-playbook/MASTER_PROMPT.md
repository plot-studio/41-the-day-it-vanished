# Master prompt

Plans, builds, animates, renders and checks the whole film.

Open your coding agent in your project folder. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Work as my director, technical artist and sound designer. Make a complete, original vertical horror film entirely in code: one continuous handheld shot in which something enormous turns out to be alive. Finish with a rendered, checked video.

My film
- Place: [an ordinary location]
- Time of day: [blue hour, just before sunrise]
- What looks fixed: [a familiar landmark or structure]
- First impossible movement: [what moves]
- Creature: [its silhouette and one strange biological function]
- What it does when it notices the observer: [reaction]
- Last thing we see: [detail]
- Length: [15 to 22 whole seconds]
- References, if any: [a local folder of clips I'm allowed to study]
Make sensible choices for anything I left blank.

Setup. If this folder or my download has the example project (film.py and src), work in a new copy of it and use its shot as a working example, not as my film: give mine its own setting, observer and creature. Run python3 film.py check first. If the project isn't available, or this computer has no Metal GPU, build the same pipeline with a local 3D renderer this computer can run. Either way, use only code: no paid generation, AI-generated footage, image animation, copied characters, sampled soundtrack or gore. If I supply references, study each full timeline and its sound for the time of the first movement, the scale cues and what stays hidden at the cut. Then invent your own anatomy, composition, action and sound.

Story. Open in one handheld shot at eye height. Within the first two seconds, let a massive shape move behind a recognizable object, and let the phone react slightly late. Keep foreground scale cues in view as the observer retreats one step. Make a close crossing disturb a few nearby objects in sequence. Let the creature almost stop while loose tissue keeps swinging, and briefly pull the ambient sound down. Then turn a central feature toward the observer, let it open unevenly, and cut before the action resolves. No titles, captions or credits.

Place and light. Model the location in metres, with wet ground, real depth and signs of use where they suit the story. Shape silhouettes with the actual lighting: a dark blue-gray sky with a lighter patch behind the upper body, warm lamps with localized scattering, broken wet reflections and a shadow passing across the set. Tune a slow upper mist and a faster low layer separately, and keep one dark, solid silhouette visible through the gaps. Avoid a uniform tint, crushed shadows and a bright halo around distant anatomy. In the example, the set is in src/station.hpp and the light and mist are in src/look.metal; keep lamp positions matched between camera.hpp and look.metal.

Creature. Use swept cross sections, continuous normals, curved joints, anchored feet, changing tendon tension, loose filaments and a local axis for the final turn. Give the skin grooves, irregular roughness and cool edge highlights that follow the bending surface. Keep detail in the rim of the opening while its interior falls into darkness. In the example, this is src/organism.hpp.

Camera and reactions. Animate the observer by hand at eye height, with hesitation, weight and a moment of stillness. Use one clock for footsteps, body compression, brief camera shock, and the later cable motion, surface waves, dust or leaves. Make only the relevant lamps flicker. Sample the whole movement for intersections and sliding feet. In the example, the camera is src/camera.hpp and the clearance test is src/clearance.cpp; update the test for the new geometry.

Sound. Synthesize it in stereo: shaped noise, resonators, low pressure, electrical hum, material creaks and a passing gust that moves across the screen. Put a short dip in the mix before the final turn. Avoid music, a generic roar or a sudden jump in level. In the example, this is src/sound.cpp.

Review before the full render. Make a sheet of test frames, then a low-resolution preview of the whole film with sound (python3 film.py check and python3 film.py preview in the example). Watch it muted, then listen. Inspect full-size frames from the first movement, the landing, the crossing and the last second. Check luminance, mist continuity, moving shadows and legibility at phone size. Fix what's wrong, time a few full-size frames and tell me the estimated render time.

Render and export. Render every frame at 1080 × 1920 and 30 fps, with eight shutter samples per frame when practical. Export H.264, yuv420p, faststart, with 48 kHz stereo AAC: one full-quality film, one smaller copy that plays easily on a phone, a vertical thumbnail and a contact sheet of the timeline. In the example, set the output name and still times in film.py, then run python3 film.py --seconds [length].

Final check. Decode the finished files from start to finish. Inspect the whole timeline, listen to the finished track in stereo and mono, check impact timing and peaks, and fix problems before you call it done. Then show me the film, with its measured length, file sizes and render time, and any limitations.
````
