# Start here

**Cinematic Nightmares — 3D Horror Animation** helps you make an original horror short with AI and code: one handheld shot in an ordinary place where something enormous turns out to be alive. Your coding agent plans the shot, builds the place and the creature in code, animates and renders every frame locally, synthesizes the sound and checks the actual result. No AI video generator is involved.

## You need

- A coding agent that can run commands on your computer, such as Codex or Claude Code
- An ordinary place and one thing in it that shouldn't move
- For the example project's own renderer: a Mac with a Metal GPU and about 8 GB of free disk space

## Set up

Open your coding agent in this folder and send the prompt in `INSTALL_PROMPT.md`. It checks your tools, asks before installing anything and tests the example project.

## Then pick one of two ways

| Way | How |
| --- | --- |
| **Master prompt** (quickest) | Open `MASTER_PROMPT.md`, copy the prompt, fill in the brackets and send it. |
| **Five-step workflow** (most control) | Use the prompts in `universal-prompts/` in order, 01 to 05, in the same conversation and project folder. |

Both use the example project as a working base when your computer can run it.

## Also in this folder

| Folder | What it is |
| --- | --- |
| `examples/the-fog-has-legs/source/` | The complete source of the demo film, with a guide to rebuilding it and changing it. |
