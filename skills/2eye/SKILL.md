---
name: 2eye
description: >
  Manual "second eye" (2eye) mode — bring in OpenAI Codex (GPT, a different
  model family) as a sideways executor within the current Claude Code session, on
  ANY primary model (Opus/Sonnet). Turn on when the user invokes /2eye,
  OR when the task hits a Codex trigger: risky/irreversible (auth, money,
  migrations, data loss), a large refactor, stuck after 2 attempts, a contested
  plan/architecture, a code-driven video pipeline (Remotion/ffmpeg/editing scripts),
  a security review of a branch. Do NOT turn on for taste/design/UI/text/artistic
  video editing — that's Claude's strength. Codex advises or drafts —
  Claude always reviews and accepts.
---

# 2eye — second eye (Codex sideways)

## What this is

Orchestration has two axes. The **"downward"** axis is delegating to Claude
subagents for context economy and isolation (mechanics → Sonnet, long digging →
an isolated read-only agent). This skill is the **"sideways"** axis: bring in
**Codex (OpenAI GPT)**, a different model family, where an independent check or
its own particular strength is valuable.

Why sideways, not downward: Codex and Claude are trained by different labs and
**make uncorrelated mistakes**. Agreement between the two counts for more than
self-review; "a reviewer who didn't write this code" catches the author's blind
spots. This isn't a replacement for Claude — it's insurance and reinforcement.

The primary model drives the task itself and always remains the one that reviews and accepts.

## Requirements

You need the OpenAI Codex CLI (`codex`) installed and logged in. The easiest way —
the official plugin [`openai/codex-plugin-cc`](https://github.com/openai/codex-plugin-cc):
it provides the commands `/codex:review`, `/codex:rescue`, `/codex:adversarial-review`, and
the subagent `codex:codex-rescue`. Log in via a ChatGPT subscription or an API key
(`codex login`). Without Codex installed, this skill does not work.

## When to turn on (triggers)

| Trigger | Mode | Why Codex |
|---|---|---|
| Risk/irreversible: auth, money, migrations, data loss | `review` / `challenge` | high cost of error → an independent eye |
| Security review of a branch | `challenge` | uncorrelated holes |
| Large/extensive refactor | `refactor` | Codex's strength — large-scale edits, driving to correctness |
| Stuck after 2 of your own attempts | `debug` | persistent deep debugging |
| Contested plan/architecture | `challenge` | adversarial breakdown before something irreversible happens |
| Code-driven video pipeline: Remotion, ffmpeg, editing scripts | `refactor` / `debug` | a persistent pipeline engineer (mechanics, not artistic editing) |

**When NOT to turn on:** taste, design/UI, text, copywriting, the artistic side
of editing (rhythm/emotion). Claude is stronger there — Codex isn't called even in this mode.

## Modes

| Mode | What it does | Sandbox |
|---|---|---|
| `review` | second opinion on the current diff/decision | `codex_locked.py read` |
| `refactor` | Codex refactors → **Claude reviews its diff and accepts** | `codex_locked.py write` in a separate worktree |
| `debug` | hand off a stuck bug for deep debugging | `read` (or `write` for the fix) |
| `challenge` | contest a plan/architecture/decision | `codex_locked.py read` |

The mode can be named explicitly (`/2eye refactor …`) or picked automatically by trigger.

## Working discipline

1. **Spec packing.** Codex does NOT see the current conversation — the brief must be
   self-contained, following this template:
   ```
   Goal: <one sentence>
   Files: in scope: <paths> / out of scope: <everything else>
   Constraints: <what must not change, style, versions>
   Definition of done: <exact command/check>
   Report format: <required response structure>
   ```
2. **Least-privilege sandbox.** `review`/`challenge` → `codex_locked.py read` (Codex reads
   only the given folder and writes nothing). `refactor`/write-`debug` → `codex_locked.py write`,
   and only in a separate branch/worktree (the "one writer per file set" rule).
3. **Acceptance gate.** A result without the required structure or without
   verification output = a failed delegation, **do not integrate it**. The primary
   model reviews Codex's diff instead of pasting it in blindly.
4. **Two failures → do it yourself.** Don't repeat the same brief verbatim (a failure means
   the brief was missing something — add what's missing). Two failures on the same subtask → do it yourself.
5. **Subscription quota is shared** with ChatGPT → call Codex **selectively**, not on every step;
   limit cross-review rounds (otherwise it's an endless back-and-forth).

## How to call Codex technically

Do NOT call plain `codex exec --sandbox read-only|workspace-write`. A canary test showed:
both sandbox modes block writes but still let Codex **read the whole disk**; MCP servers from
`~/.codex/config.toml` (computer use and the like) run outside the sandbox; and some terminals
put a `codex` wrapper first on PATH that attaches extra MCP servers. `codex_locked.py` (next to
this file) closes all three: the real binary resolved with `realpath`, `--ignore-user-config`,
and a permission profile limited to one folder, network off. Denials then come from the OS sandbox.

- **Read** (review, challenge, debug without a fix) — the main path:
  `python3 <skill dir>/codex_locked.py read <folder> <brief.txt> <answer.txt>` → read `answer.txt`,
  accept it as the report. Codex sees only `<folder>`: put a copy of the relevant files there
  rather than your whole home directory. Runs alongside the main work (an independent Bash call).
- **Write** (refactor, debug with a fix):
  `python3 <skill dir>/codex_locked.py write <worktree> <brief.txt> <answer.txt>` → then review
  `git diff` in the worktree. Git does not work for Codex there (the shared `.git` is outside),
  so tell it "edit files, do not commit"; Claude commits.
- **Check the lock** after updating Codex: `python3 <skill dir>/codex_locked.py --canary` → PASS.
- **The plugin** (`/codex:review`, `/codex:adversarial-review`, `/codex:rescue`, the subagent
  `codex:codex-rescue`) starts `codex app-server` with your user config and full-disk reads.
  Use it only when the user typed the command themselves, not as an automatic 2eye call.
- The script does not pass `--model`: Codex uses its own default.

## Golden rule

**Codex advises or drafts — Claude decides and accepts. Always.**

## Relationship to adjacent patterns

- The "downward" axis (delegating to Claude subagents for context economy and isolation) is
  a separate pattern; 2eye doesn't duplicate it, it complements it with the "sideways" axis.
- [`senior-fable`](https://github.com/AndyShaman/senior-fable) — orchestration with
  subagent delegation and an optional second opinion from Codex; 2eye is broader in
  model scope and focused solely on Codex.
- A multi-model council on a single question (the council pattern) can include Codex
  as a separate voice; 2eye is about delegating one task to one Codex.
