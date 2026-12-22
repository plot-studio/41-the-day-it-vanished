# Start here

**The Cinematic Space Playbook** helps you make an original, cinematic space animation with AI and code: a black hole, a galaxy, a star or another space subject. Your coding agent studies credible science sources and your style references, renders every frame with code and checks with you at each step. No AI video generator is involved.

## You need

- A coding agent that can run commands on your computer, such as Codex or Claude Code
- A subject for your film
- Optionally, 3–5 short videos in the style you want (videos you have permission to study)

## Set up

1. Make a new, empty project folder. If you have style references, put them in a `references` folder inside it.
2. Open your coding agent in the project folder.

## Then pick one of three ways

| Way | How |
| --- | --- |
| **Master prompt** (quickest) | Open `MASTER_PROMPT.md`, copy the prompt, fill in the blanks and send it. It stops at each checkpoint for your approval. |
| **Five-step workflow** (most control) | Use the prompts in `universal-prompts/` in order, 01 to 04, and 05 if you want to make the result reproducible. Each one stops and waits for you. |
| **Installable skill** | Install `skills/cinematic-space-builder/` (see `README.md`), then ask your agent for a space animation. |

All three follow the same steps and stop at the same checkpoints. `QUICK_START.md` has a few more tips. The workflow runs on any computer your agent can render on.

## Also in this folder

| Folder | What it is |
| --- | --- |
| `format-guides/` | Creative and technical notes for cinematic space films. |
| `examples/falling-into-a-black-hole/` | The original prompt and the complete source code of the demo film. Its renderer needs a Mac with a Metal GPU. |
