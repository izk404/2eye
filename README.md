# 2eye — second eye

> Claude Code skill: bring in **OpenAI Codex** (GPT) as a sideways look from a different model family — wherever an independent check or its particular strength is valuable.

## Idea

Orchestration works along two axes:

- **The "downward" axis** — delegate to Claude subagents (mechanical work → Sonnet, long digging → an isolated agent). Saves cost and keeps context clean.
- **The "sideways" axis** (this skill) — call in **Codex**, a different lab. Claude and Codex make uncorrelated mistakes, so the second agent catches the first author's blind spots.

Not a replacement for Claude, but insurance and reinforcement. Codex advises or drafts — **Claude always reviews and accepts**.

## When to turn it on

`review` · `refactor` · `debug` · `challenge` — triggered by: risk/security (auth, money, migrations), a large refactor, being stuck after 2 attempts, a contested plan, a code-driven video pipeline (Remotion/ffmpeg). **Not** for taste/design/UI/text — that's Claude's strength.

Full description, modes, and discipline are in [`skills/2eye/SKILL.md`](skills/2eye/SKILL.md).
See it in action on the [about page](https://izk404.github.io/2eye/).

## Requirements

An installed and logged-in [OpenAI Codex CLI](https://github.com/openai/codex). The easiest route is the official [`openai/codex-plugin-cc`](https://github.com/openai/codex-plugin-cc) plugin (provides `/codex:review`, `/codex:rescue`, `/codex:adversarial-review`, and the `codex:codex-rescue` subagent). Log in with `codex login` (ChatGPT subscription or API key).

The skill calls Codex through `skills/2eye/codex_locked.py`, which locks it to one folder: plain `codex exec --sandbox read-only` still reads the whole disk. Check the lock with `python3 ~/.claude/skills/2eye/codex_locked.py --canary`.

## Installation

Copy the skill folder into your Claude Code skills:

```bash
git clone https://github.com/izk404/2eye
cp -r 2eye/skills/2eye ~/.claude/skills/2eye
```

Then invoke `/2eye` (or `/2eye refactor <task>`).

## License

[MIT](LICENSE)
