# Prompt guide (Flow / Veo, Kling, Hailuo...)

## Why the first attempt failed (keep in mind)
- Words like "hand-drawn", "painterly", "fairy-tale", "illustration" give a storybook picture, not an anime film frame.
- Video prompts with several actions per shot ("key spins, robot grips, leaps, camera follows") produce floaty, morphing motion.
- Rigid, detailed characters (tin robot) show every AI morph. Use characters that tolerate it.

## Image (first frame)
`[shot size + angle] of [CHARACTER names in CAPS] [one pose], [where], [light / the one warm accent].` + style block.

Style block (the example's, matched to the reference frames):
```
Anime movie screenshot, high-budget 2020s Japanese anime film, cel-shaded characters with clean thin lineart, softly painted background, child's bedroom at night, deep blue monochrome palette, cold moonlight beam through the window, dark shadows, soft bloom around light sources, one small warm crescent-moon nightlight as the only warm accent, 16:9 widescreen. No text, no watermark.
```
If the tool accepts a style reference image, attach one of the user's reference frames (`ai-horror-short/style-ref/`, local only) for the LOOK only; characters stay ours.

## Video (image-to-video, first frame = the image above)
One small action, then the suffix for the shot's `motion`:
- subtle: `Japanese 2D anime animation, limited animation, camera locked off, only small subtle movement, everything else stays still, no 3D, no morphing, no new characters, no dialogue, no music.`
- action: `Japanese 2D anime action animation, fast smeared motion with heavy motion blur, short and impactful, no 3D, no new characters, no dialogue, no music.`
(`assemble.py --prompts` appends these automatically.)

Use only the best part of each generation (set `start`/`dur`); AI clips usually morph more in the second half.

## Characters that tolerate AI morphing
| role | good | avoid |
|---|---|---|
| monster | ink / smoke / charcoal blob, simple white eyes, needle teeth | detailed armour, faces with expressions |
| guardian | plush / knitted / ragged stitched toy, sketchy lines | rigid metal robot, glossy plastic |
| child | simple TV-anime face, asleep (barely moves) | awake, talking, complex hands |

## Original story seeds (same genre, not the reference's)
| guardian | monster | weapon | twist |
|---|---|---|---|
| knitted cat doll (marble eye) | ink creature under the bed | knitting needle + red yarn | more ink fingers over the bed edge |
| patchwork owl plush | smoke thing in the mirror | button-thread lasso | the mirror fogs from inside |
| sock-puppet dragon | shadow from the toy chest | matchstick flame | the chest lid lifts again |
| old felt dog | ink drip from the ceiling | a bell collar | a new drip lands on the pillow |
