# 🧸 Kindergarten Teacher (ครูอนุบาล) — a Claude skill

**TL;DR (ไทย):** สกิลที่ทำให้ Claude สร้างผลงานแบบ "เด็กหลายคนแข่งกัน" — คนแรกทำเต็มที่ คนต่อไปต้องต่อยอดและชนะคนก่อนหน้า แล้ว "ครู" ที่ล็อกเกณฑ์ไว้ก่อนมีผลงาน จะตรวจแบบปิดป้ายชื่อ เลือกผลงานที่ดีที่สุด และรับฟีดแบ็กมาสอนเด็กรอบต่อไป

**TL;DR (EN):** A skill that makes Claude produce work like competing kids plus a strict teacher. Kid 1 does its best, each next kid must beat the previous one on substance (not length), and a teacher who **locked the rubric before any draft existed** grades all drafts blind, picks the best one, and turns your feedback into lessons for the next round.

![demo](examples/entropy-reels/preview.gif)

*Demo output: a 28-second Reels animation (code + MP4) made with this skill. See [examples/entropy-reels](examples/entropy-reels).*

## How it works

```
Teacher: extract hard requirements + write 4-6 scoring criteria  (LOCKED)
   |
Kid 1: full, finished work
Kid 2: list real weaknesses of kid 1 -> build on it -> must win on substance
Kid 3..N: same (2-5 kids, default 3; may concede if nothing real is left to win)
   |
Teacher: grade ALL drafts, shuffled A/B/C labels
         gate (meets the brief?) -> score /100 with evidence -> pick best
         < 85 ? -> homework sheet (top 3 deductions) -> max 2 fix rounds
   |
You: get the winner + a short scorecard
Your feedback -> teacher first -> criteria update + reusable lessons -> kids retry
```

### Design decisions

| Decision | Why |
|---|---|
| Rubric is written and locked **before** any draft | Otherwise the grader drifts toward whatever it read last |
| Kids see the hard requirements but not the score table | Compete on real quality, not on point-chasing |
| "Winning" = better substance, never longer/more complex | Competition alone inflates and bloats work |
| A kid may concede | Forcing a win degrades good work |
| Teacher grades every draft with shuffled labels | The last draft is not automatically the best |
| 2-5 kids, default 3 | Gain is biggest from kid 1 to 2, then diminishes |

## Install

**Claude Code** (try locally):

```bash
mkdir -p ~/.claude/skills
cp -r skills/kindergarten-teacher ~/.claude/skills/
```

**claude.ai:** download `dist/kindergarten-teacher.zip` (the zip's top level is the skill folder, as Claude requires), then upload it under **Customize > Skills** and switch it on. See Anthropic's guide: https://claude.com/docs/skills/how-to

## Use

Say the name or ask for maximum quality on something that matters:

- `ใช้ครูอนุบาล ทำ <งานของคุณ>`
- `Use the kindergarten teacher skill: <task>`
- `ขอระดับโลก / best possible: <task>`

It uses roughly 3-6x the tokens of a normal answer, so it deliberately **does not** fire on trivial tasks or quick factual questions.

## Evidence (read this before believing the hype)

One real task so far: *"code an animation for a funny, absurd, educational Reels clip"* → [full write-up](examples/entropy-reels/README.md).

| Draft (blind label) | Who | Score /100 |
|---|---|---|
| C | Kid 1 | 61 |
| A | Kid 2 | 75 |
| B | Kid 3 | 84 → **87** after one teacher-ordered fix round |

### Honest limitations

- **n = 1.** One task, one run.
- **The judge is Claude itself**, in the same session (labels were blinded, but it is not an independent or human evaluation).
- **No baseline yet.** I have not compared against a plain one-shot answer to the same prompt, so "better than without the skill" is *unproven*.
- Tested in a single claude.ai thread (roles simulated sequentially). Subagent mode in Claude Code is designed but untested.
- Thai-first instructions.

### Roadmap

- [ ] Baseline comparison (skill vs. one-shot) on 5+ tasks, using Anthropic's `skill-creator` evals
- [ ] Non-visual tasks (long writing, code, slides)
- [ ] Test the subagent mode in Claude Code
- [ ] English version of the skill

## License

Thanon Ao-in
