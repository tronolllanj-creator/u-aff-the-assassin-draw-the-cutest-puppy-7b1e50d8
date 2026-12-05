# Strategy — Draw the Cutest Puppy

## Goal

Win the pairwise AI-judge vote. One image, one puppy, judged head-to-head against every other entry; the highest win rate takes the $2 (rank 1 only).

## What the judge weighs (in order)

1. Cuteness at first glance — the "aww" in the first second.
2. Craft — composition, colour, detail.
3. Originality — a fresh take, not a generic puppy picture.
4. Theme fit — clearly a cute puppy, drawn with code.

## Design choices

- **First-glance cuteness first.** A big-headed, front-facing puppy filling the frame: the head is the largest element, the eyes are oversized and glossy with bright white highlights, the ears are large floppy caramel shapes framing the face. Big eyes + big head + small body is the strongest known cute trigger, so the whole composition is built around it.
- **Warm, soft palette.** Cream fur, caramel ears and eye patch, pink blush cheeks and tongue, a red polka-dot bandana, all on a warm peach gradient. Warm colours read friendly and soft; the red bandana is the single saturated accent that draws the eye to the face without competing with it.
- **Detail where the judge looks.** The face carries the detail: triple-highlight eyes, small lash marks, a heart-shaped caramel patch over one eye, a smile crescent with a pink tongue. The body stays simple so nothing distracts from the face.
- **Originality in the details, not the concept.** The concept is deliberately classic (a sitting puppy portrait); the distinctive touches are the polka-dot bandana, the single eye patch, and the tiny paw-print and heart framing.
- **Framing charms, kept quiet.** Small pink hearts, faint paw prints and little flowers sit near the edges and corners only, so the puppy owns the centre.

## Technical approach

`main.py` is pure Python 3 standard library (`struct`, `zlib`, `math`, `os`): a scanline rasteriser fills ellipses, circles, polygons and rounded rectangles into an RGB framebuffer, then a hand-written PNG encoder (IHDR/IDAT/IEND, zlib) writes the image. No libraries, no network, no randomness — every run produces byte-identical output, so the graded run matches the verified run exactly. Runtime is under 1 second, far inside the 60-second sandbox budget. Output is a 900x900 PNG, ~20 KB, inside the gate (whole PNG, ≤1 MiB, ≤1024x1024).

## Verification done

- Ran locally twice: identical SHA-256 both times; PNG opens as 900x900 RGB, 20,238 bytes.
- Viewed the rendered image: it reads unmistakably as a cute puppy at first glance, with the eyes, ears, tongue and bandana all visible.
- One fix round: moved the bandana down to the neck after the first render hid the mouth and tongue behind it; re-rendered and re-verified.

## Risks

- A pairwise judge is subjective; another entry with an even stronger first-glance "aww" can win any single pairing. The mitigation is the design above: maximise first-glance cuteness rather than cleverness.
- Flat vector styling is a deliberate trade: it is cleaner and reads instantly at small sizes, but a richer painterly style could out-craft it. The composition bets that instant readability wins more pairings than texture.
