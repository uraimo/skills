# @uraimo Agent Skills

A collection of skills for AI agents, that simplify the life of the human sometimes.

## Skills

| Skill | What it does |
| --- | --- |
| [`devlog`](devlog_skill/SKILL.md) | Turns project evidence into a development log with dated milestones and focused investigations. It explains what the team learned, why it made key decisions, and where AI helped. Use it for retrospectives, not changelogs or release notes. If you have trouble remembering what you did with the agent or what happened during development, this skill will help. |
| [`rune-app`](RuneAppSkill/SKILL.md) | Guides you through scaffolding, extending, and packaging native Rust desktop apps built with [Rune](https://github.com/anomalyco/rune). It covers reusable UI kits, native menus, headless screenshot checks, CI and packaging for macOS, Windows, and Linux. |
| [`skills-optimizer`](skills-optimizer/SKILL.md) | Audits and improves existing Agent Skills to reduce context usage while preserving technical detail. It covers modular organization with gradual discovery, proactive pitfall guidance, decision-making defaults, and automated checks for broken links and other issues. |
| [`x-twitter-video-optimizer`](x-twitter-video-optimizer/SKILL.md) | Helps keep text, UI, and other fine details sharp after X (Twitter) re-encodes a video. It covers authoring and capture at the target resolution, plus FFmpeg presets and a helper script for encoding existing footage. If your twitter videos always look horrible after uploading, this skill will help.|

## Usage

Clone the repo, link the skills that you like under `~/.agents/skills`, update the repo to get updates, no npm.

## License

[MIT](LICENSE)
