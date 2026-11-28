# Example: "ทำไมห้องรกเอง" (Why does your room get messy by itself?)

![preview](preview.gif)

**Task given to the skill:** write code that creates an animation to accompany an educational clip about *anything*, funny/absurd/quirky, Reels format, with quirky line-art characters.

**Result:** `entropy_reels.py` renders a 28 s, 1080x1920, 24 fps silent MP4 (`entropy_reels.mp4`) about entropy and the second law of thermodynamics, with a messy-room analogy.

## Process

1. **Teacher** locked the rubric first ([rubric.md](rubric.md)): 5 pass/fail requirements + 100 points (knowledge 20, jokes 25, characters/motion 25, Reels fit 15, code 15).
2. **Kid 1** ([drafts/kid1_first_draft.py](drafts/kid1_first_draft.py)): complete working video. Weaknesses found by the next kid: captions overlapped objects, stiff characters, static lines, head collided with the gremlin at the ending.
3. **Kid 2** ([drafts/kid2_patched.py](drafts/kid2_patched.py)): patched kid 1: captions moved to the top safe area, line "boil", squash and stretch, screen shake, speech bubbles, onomatopoeia.
4. **Kid 3** ([drafts/kid3_patched.py](drafts/kid3_patched.py)): fixed science claims (second law wording + "this is an analogy" note), bigger text, auto-fit captions, ending call-to-action, a peek-from-the-edge gag.
5. **Teacher** graded all three with shuffled labels A/B/C, then ordered one fix round for the best draft (small text, static card scene, no ending gag). Final: `entropy_reels.py`.

| Blind label | Draft | Score | Main deductions |
|---|---|---|---|
| C | Kid 1 | 61 | overlapping captions, stiff motion, no jokes beyond the premise |
| A | Kid 2 | 75 | more fun, but over-claims the science |
| B | Kid 3 | 84 -> 87 | text too small, static middle section, no ending gag (fixed) |

## Run it

```bash
pip install pillow          # needs Pillow with raqm for Thai shaping, and ffmpeg on PATH
# edit FONT in entropy_reels.py to a Thai-capable bold font on your machine
python entropy_reels.py video out.mp4
SCALE=0.5 python entropy_reels.py video preview.mp4     # faster preview
python entropy_reels.py sheet sheet.png 1 5 9 14 20 25  # contact sheet of chosen timestamps
```

Not verified: motion feel (checked via still frames only), audio (none).
