# Cinematic Space Playbook

A free workflow for making original, cinematic space animations with a coding agent: researched from credible science sources, styled from references you choose and rendered entirely by code.

By [@itsmarinasid](https://x.com/itsmarinasid). Version 1.0, December 2026.

## How it works

You give a coding agent a subject, and optionally a few style references. It studies the references and the science, proposes concepts and a storyboard, builds a preview with a renderer your computer can run, reviews the actual frames with you, then renders and verifies a clean master and a social version. Every frame is drawn by code the agent writes, so you get editable source as well as a video.

There are three ways to run it, all with the same steps and approval checkpoints:

1. **Master prompt** (`MASTER_PROMPT.md`): one prompt for the whole workflow.
2. **Five-step workflow** (`universal-prompts/`): one prompt per step.
3. **Installable skill** (`skills/cinematic-space-builder/`): for Codex and Claude Code.

## Contents

```
START_HERE.md                         one-minute overview
QUICK_START.md                        setup and tips for each step
MASTER_PROMPT.md                      the whole workflow in one prompt
universal-prompts/                    the same workflow as five step-by-step prompts
  01_analyze_references.md
  02_build_animation.md
  03_review_and_improve.md
  04_render_full_video.md
  05_reusable_engine.md
skills/cinematic-space-builder/SKILL.md   the same workflow as an agent skill
format-guides/cinematic_space.md      creative and technical notes
examples/falling-into-a-black-hole/
  original_prompt.md                  the prompt behind the demo film (sanitized)
  poster.jpg, contact_sheet.jpg       stills from the film
  source/                             the film's complete renderer and score code
CREDITS.md                            inspiration, scientific sources, what is artistic
LICENSE                               MIT, for everything in this folder
```

## The demo film

**Falling Into a Black Hole**: 24 seconds, 1080 × 1920 at 30 fps, H.264 with stereo AAC. Made with GPT-6.3 Astra from one prompt, in 19 min 36 s of measured production time, with $0 in video-generation credits. The picture is a Metal GPU shader with an Objective-C++ host, the score is synthesized in C++, and Python drives FFmpeg for the exports and checks. Details are in `examples/falling-into-a-black-hole/source/TIMING.md`.

The light paths are computed for a non-rotating black hole. The crossing of the event horizon at the end is an artistic interpretation: the calculation stays outside the horizon.

## What's tested and what isn't

| | Status |
| --- | --- |
| **Falling Into a Black Hole** | Made end to end from the single prompt in `examples/falling-into-a-black-hole/original_prompt.md`. |
| **Rebuilding the demo from `source/`** | Tested on an Apple silicon Mac: a clean full rebuild reproduced the clean master bit for bit. Needs a Mac with a Metal GPU; not tested on other Macs. |
| **Universal prompts, master prompt and skill** | Written from that project so they work for other subjects and computers. Not run end to end in this form yet. |
| **Other subjects, and Windows or Linux** | Not tested yet. The renderer would need to be rebuilt for them. |

## Installing the skill (optional)

The skill is the same workflow, packaged so your agent can follow it when you ask for a space animation. Run these commands from inside this folder.

**Codex** looks for skills in `.agents/skills/` inside your project, and in `~/.agents/skills/` for all projects:

```bash
mkdir -p ~/.agents/skills && if [ -e ~/.agents/skills/cinematic-space-builder ]; then echo "Already installed: nothing was changed."; else cp -R skills/cinematic-space-builder ~/.agents/skills/; fi
```

Then type `$cinematic-space-builder` (or choose it from `/skills`) and describe your animation. Restart Codex if the skill doesn't appear.

**Claude Code** looks for skills in `.claude/skills/` inside your project, and in `~/.claude/skills/` for all projects:

```bash
mkdir -p ~/.claude/skills && if [ -e ~/.claude/skills/cinematic-space-builder ]; then echo "Already installed: nothing was changed."; else cp -R skills/cinematic-space-builder ~/.claude/skills/; fi
```

Then type `/cinematic-space-builder` and describe your animation. Start a new session if it doesn't appear.

These commands never overwrite a skill that's already installed. To update it, remove or rename the old folder first.

To install it for one project only, copy the folder into that project's `.agents/skills/` (Codex) or `.claude/skills/` (Claude Code) instead.

Other agents: use `MASTER_PROMPT.md`, which works anywhere you can paste text.

## What's not included

- No reference films or footage. They're credited in `CREDITS.md`.
- No rendered films. `sh render.sh full` in `examples/falling-into-a-black-hole/source` rebuilds them on a Mac with Metal.
