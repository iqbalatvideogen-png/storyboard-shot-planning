# Storyboard & Shot Planning

> Turns script + word timings into a timed shot list (shots.json) where every visual explains the narration.

Part of the **[AI Video Production Skills](https://github.com/iqbalatvideogen-png/AI-Video-Production-Skills)** library (Visual craft). Version 1.2.0.

Turns an approved narration script and its word timings into a shot-by-shot storyboard (storyboard/shots.json) with one idea per shot, timed cuts on spoken words, shot sizes, camera intent, on-screen text and sound cues. Use when the user asks to "storyboard this", "make a shot list", "plan the shots", "break the script into scenes", "what should be on screen", "visualise this script", "animatic", or needs to time visuals to a voiceover for an explainer, YouTube video, documentary or Short/Reel/TikTok. Includes a script that builds a starter shots.json from [B01]-tagged script.md plus words.json, shot-length rules (2-6 s explainers, 3 s or less for Shorts), the two-second no-text test and a visual metaphor finder that maps abstract concepts to concrete images.

## Install

Claude Code (personal skills folder):

```bash
git clone https://github.com/iqbalatvideogen-png/storyboard-shot-planning.git ~/.claude/skills/storyboard-shot-planning
```

Project-only install: clone into `<your-project>/.claude/skills/storyboard-shot-planning` instead.

Claude.ai / Claude Desktop: download this repo as a ZIP and upload it under Settings → Capabilities → Skills.

Check: start Claude Code and ask *"What skills do you have for video?"*. `storyboard-shot-planning` should be listed.

## Use

Just describe what you want; Claude loads the skill when the request matches. You can also name it:

```text
Use the storyboard-shot-planning skill to ...
```

For the full idea-to-video pipeline, also install `video-explainer`, which routes between all skills in the library.

## What's inside

```text
SKILL.md
VERSION
examples/
  frozen-lake-explainer.md
references/
  hook-and-pacing-patterns.md
  visual-metaphor-finder.md
scripts/
  shots_from_words.py
templates/
  shots.template.json
  storyboard-board.md
```

## Requirements

See the *Inputs* and *Workflow* sections of [SKILL.md](SKILL.md). Typical tools: Python 3.10+, Node 18+, FFmpeg, Playwright (Chromium) for code-rendered styles. Narration uses your own recorded voice or ElevenLabs (API key in the `ELEVENLABS_API_KEY` environment variable, never in chat).

## Credits

Original skill. Technique research drew on the MIT-licensed [DoorlessAI explainer-video](https://github.com/doorlessai/explainer-video) and [stickman-video-director](https://github.com/doorlessai/stickman-video-director) projects; no code or text was copied from them.

## License

MIT. See [LICENSE](LICENSE).
