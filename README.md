# 2eye — второй глаз

> Claude Code skill: задействовать **OpenAI Codex** (GPT) как боковой взгляд из другой модельной семьи — там, где ценна независимая проверка или его сила.

*A Claude Code skill that brings **OpenAI Codex** in "sideways" as a second, uncorrelated pair of eyes — for risky/irreversible changes, large refactors, stuck debugging, plan challenges and code-driven video pipelines. Codex advises or drafts; Claude always reviews and accepts.*

## Идея

Оркестрация двухосевая:

- **Ось «вниз»** — делегировать Claude-субагентам (механика → Sonnet, долгие раскопки → изолированный агент). Экономия и чистота контекста.
- **Ось «вбок»** (этот скилл) — позвать **Codex**, другую лабораторию. Claude и Codex ошибаются **некоррелированно**, поэтому второй агент ловит слепые пятна автора.

Не замена Claude, а страховка и усиление. Codex советует или делает черновик — **Claude всегда приёмщик**.

## Когда включать

`review` · `refactor` · `debug` · `challenge` — по триггерам: риск/security (auth, деньги, миграции), крупный рефактор, залип после 2 попыток, спорный план, код-видео пайплайн (Remotion/ffmpeg). **Не** на вкус/дизайн/UI/текст — это сила Claude.

Полное описание, режимы и дисциплина — в [`skills/2eye/SKILL.md`](skills/2eye/SKILL.md).
Наглядно — на [странице about](https://izk404.github.io/2eye/).

## Требования

Установленный и залогиненный [OpenAI Codex CLI](https://github.com/openai/codex). Проще всего — официальный плагин [`openai/codex-plugin-cc`](https://github.com/openai/codex-plugin-cc) (даёт `/codex:review`, `/codex:rescue`, `/codex:adversarial-review` и субагента `codex:codex-rescue`). Логин: `codex login` (подписка ChatGPT или API-ключ).

## Установка

Скопировать папку скилла в свои Claude Code skills:

```bash
git clone https://github.com/izk404/2eye
cp -r 2eye/skills/2eye ~/.claude/skills/2eye
```

Затем вызывать `/2eye` (или `/2eye refactor <задача>`).

## Лицензия

[MIT](LICENSE)
