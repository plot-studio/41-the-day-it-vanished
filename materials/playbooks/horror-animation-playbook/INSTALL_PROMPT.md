# Set up the software



Open your coding agent in your project folder. Copy everything inside the box below into your coding agent. Replace anything in [BRACKETS] first.

````text
Set up this computer to build and render code-driven 3D animation. Only check, install and test the software: don't design or start a new animation yet. Tell me what you're doing at each step.

1. Find the example project. It's the folder that contains film.py, dependencies.txt and src. Look in the current folder first, then in my Downloads folder for horror-animation-playbook or horror-animation-playbook.zip. If it's still zipped, unzip it next to the ZIP without overwriting anything. The project is inside it, in examples/the-fog-has-legs/source. If you can't find it, ask me where it is. Read dependencies.txt and the scripts before running them.

2. Check what this computer has and report the versions: operating system, processor, free disk space (aim for 8 GB), Metal graphics support, Apple's developer tools (xcrun --find clang++ and xcrun --show-sdk-path), Python 3.9 or newer, FFmpeg with the libx264 and AAC encoders, ffprobe, and cwebp. VideoToolbox is optional. No Python packages are needed.

3. Install only what's missing, and wait for my yes before installing anything. For the Apple tools, start xcode-select --install and explain any dialog I need to complete. If Homebrew is already here, use it for whichever of python, ffmpeg and webp is missing. If it isn't, explain its official setup and let me decide. Don't run a downloaded script you haven't reviewed, and never ask me for a password in this chat.

4. On Windows or Linux, set up Python, FFmpeg and the WebP tools, then tell me which local 3D renderers this computer can run. The example's renderer needs a Mac with a Metal GPU, so don't claim it works here and don't try to port it.

5. On a Mac, test the setup from the project folder, in a session that can use the GPU. Run python3 film.py check and look at the ten test frames in build/tests.jpg. Then run python3 film.py preview and confirm that build/motion.mp4 plays 20 seconds of picture and sound. If something fails, find the cause and try again inside the project folder.

6. Finish with a short report: what was already installed, what you added, the test results, and anything that still needs me.
````
