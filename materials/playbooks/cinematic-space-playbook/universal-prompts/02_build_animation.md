# 02 · Build a preview

Picks the best renderer your computer can run and builds a preview.

Use this after prompt 01. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Build the approved concept as a preview, entirely with code.

1. Choose the backend that gives the best visual quality on this machine, for example a GPU shader renderer (Metal, OpenGL, Vulkan or WebGPU) or Blender with Python. Explain why and what it won't do well. Don't choose a lower-quality path only because it's faster. Ask before installing anything large or system-wide.

2. Put the source in ./src. Keep scene and camera, procedural asset generation, rendering, compositing, audio and encoding separate. Use fixed seeds and an explicit time for every frame, so every render can be repeated exactly.

3. Build the scene: the main subject, the deep-space environment, lighting, camera path and timing. For a black hole, use physically inspired lensing or a validated numerical model, a bright, structured disk with a clean silhouette, and controlled exposure. For other subjects, choose a visual model that suits them. Keep a list of what is physically modeled and what is artistic, and never present an artistic effect as accurate physics.

4. Don't use AI video generation, paid video-generation APIs, stock footage or anything copied from the references. If you add sound, make it with code too.

5. Render a low-resolution motion preview of the whole film and full-resolution stills of key moments, including the first second and the final reveal. View them yourself before reporting.

Deliver the output paths, the exact run commands, the physically modeled and artistic lists, measured render times and an honest list of unresolved issues. Then stop for my review.
````
