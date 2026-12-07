# @uraimo Agent Skills

My collection of skills for AI agents.

## Skills

| Skill | What it does |
| --- | --- |
| [`devlog`](devlog_skill/SKILL.md) | Turns project evidence into a development log with dated milestones and focused investigations. It explains what was learned, why key decisions were made, and where AI helped. Use it for retrospectives, not changelogs or release notes. If you have trouble remembering what you did with the agent or what happened during development, this skill will help. |
| [`rune-app`](RuneAppSkill/SKILL.md) | Guides you through scaffolding, extending, and packaging native Rust desktop apps built with [Rune](https://github.com/anomalyco/rune). It covers reusable UI kits, native menus, headless screenshot checks, CI and packaging for macOS, Windows, and Linux. |
| [`skills-optimizer`](skills-optimizer/SKILL.md) | Audits and improves existing Agent Skills to reduce context usage while preserving technical detail. It covers modular organization with gradual discovery, proactive pitfall guidance, decision-making defaults, and automated checks for broken links and other issues. |
| [`x-twitter-video-optimizer`](x-twitter-video-optimizer/SKILL.md) | Helps keep text, UI, and other fine details sharp after X (Twitter) re-encodes a video. It covers authoring and capture at the target resolution, plus FFmpeg presets and a helper script for encoding existing footage. If your twitter videos always look horrible after uploading, this skill will help.|


## Are these skills just verbose machine generated prompts that every LLM could just zero-shot?

I understand the sentiment, no, the skills you'll find here (some more than others) are the result of learnings from long iterations and attempt to steer heavily the LLMs in a direction that at the time of publishing the agent would have not taken by itself. The objective is to save me and you time and tokens during development. I will refrain from adding skills that just impose personal preferences and pollute the context blocking the LLM from pursuing valid alternatives.

## Usage

Clone the repo, link the skills that you like under `~/.agents/skills`, update the repo to get updates, no npm.

## License

[MIT](LICENSE)
