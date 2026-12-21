# MMM 2027 MPV — Narration script (English)

Paper 826 · *RoGS-SLAM: Robust Gaussian Splatting SLAM in Dynamic Environments via Reliability-Guided Weighting*

8 segments, 295 words, target total ≈ 121 s at ~146 words/min.
Record **one file per segment**: `audio/seg01.wav` … `audio/seg08.wav` (m4a/mp3 also accepted).
Target seconds are only a guide; the video is laid out from your actual recording lengths.
See `RECORDING.md` for the how-to.

## How to read

- **RoGS-SLAM**: “rogs-slam” (rhymes with *dogs*).
- **pt2**: “P-T-two”.  **p90**: “P ninety”.  **office0**: “office zero”.
- **0.0806**: “zero point zero eight zero six”.  **0.368**: “zero point three six eight”.
- **BinGO620**: “B-I-N-G-O six-two-zero”.
- Words in *[square brackets]* are not read; they are stage directions.
- `—` = a short pause (about half a second). Speak at a calm, steady pace; do not rush.

---

## Segment 1  ·  target ≈ 13 s  ·  36 words

> A moving object leaves residuals that a rigid estimator explains by moving the camera. Unmodified, our 3D Gaussian Splatting SLAM backbone drifts to 39 to 147 centimetres on dynamic scenes — about 1.5 on static ones.

*[On screen: full-screen BONN balloon footage (a mover crosses the scene) → title card: RoGS-SLAM slides in, two stat tiles count up 39–147 cm and ≈1.5 cm]*

## Segment 2  ·  target ≈ 15 s  ·  35 words

> The usual answer: detect and discard. A class-conditioned network labels movers, and the estimator discards them. We instead trust pixels by consistency: observed flow against the flow a rigid scene would produce. Down-weighting, not removing.

*[On screen: BONN balloon frame with the dynamic mask fading in, then greyed out and crossed out (detect & discard) | the same frame with animated optical-flow arrows and a soft blue weight tint (trust by consistency)]*

## Segment 3  ·  target ≈ 15 s  ·  36 words

> RoGS-SLAM adds four components: uniform keyframe coverage, robust Huber reweighting, a lineage lifecycle, and the reliability signal. The two cues give a static confidence s and a frame-adaptive Cauchy weight, floored at 0.10: attenuated, never removed.

*[On screen: Fig. 1 with the K, R, D, L component boxes highlighted in turn → Fig. 2 with the five boxes highlighted in turn (observed flow, rigid flow, disagreement, e_flow, static confidence s)]*

## Segment 4  ·  target ≈ 15 s  ·  40 words

> On the crowd scenes the combined configuration reaches 2.2 to 2.3 centimetres, where the backbone drifts to 86 to 147, at 4.0 gigabytes. Its mask-free core needs no category label — on balloon, 12.1 centimetres against 3.1 with the mask.

*[On screen: Fig. 3 five panels wipe in left to right, slow push-in on the vanilla ghost-trail panel, then four stat cards slide up and count (2.2–2.3 cm, 86–147 cm, 4.0 GB, 12.1 → 3.1)]*

## Segment 5  ·  target ≈ 13 s  ·  32 words

> A pre-registered factorial — 8 cells, 5 sequences, 3 seeds, 120 runs — finds that component necessity is regime-dependent. No sequence supports all three, so the full bundle is nowhere strictly necessary.

*[On screen: factorial bar chart redrawn: 5 sequence groups grow bar by bar; badge slides in: 120 runs · 0 of 5 sequences support all three components]*

## Segment 6  ·  target ≈ 16 s  ·  39 words

> Given the same frozen flow, a naive p90 threshold beats the baseline on only 2 of 4 sequences, and is worse on pt2: 51.07 against 45.37. Our mechanism improves on all four, and beats the counterpart on all four.

*[On screen: same-flow bar chart (vanilla / naive p90 / ours) grows group by group, pt2 callout “naive p90: 51.07 vs 45.37 cm”, then two tally cards count 2 of 4 and 4 of 4 with per-sequence ticks]*

## Segment 7  ·  target ≈ 17 s  ·  38 words

> One intervention: a hard tracking mask held for 100 iterations instead of 10. It makes the per-frame penalty worse by 0.0806 centimetres per frame, yet full-trajectory ATE better by 1.42 centimetres. A pose claim must name its endpoint.

*[On screen: three endpoint panels redraw: bars extend from zero, values count (+0.0806, −0.0248, −1.42); banner slides in: “A pose claim must name its endpoint.”]*

## Segment 8  ·  target ≈ 17 s  ·  39 words

> A per-frame observable marks where the mask-free arm stops being sufficient. On static scenes combined is worse than the backbone: 3.82 against 0.368 centimetres. We claim no state-of-the-art accuracy. Code is at github dot com slash BinGO620 slash RoGS-SLAM.

*[On screen: boundary scatter (18 + 5 held-out points) pops in, τ line and band appear → closing card: 3.82 vs 0.368 cm, “We claim no state-of-the-art accuracy.”, Thank you, GitHub URL typed on]*

---

Total: 295 words.
