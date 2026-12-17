---
name: "ai-anime-horror-short"
description: "Plan and assemble 30–40 s wordless AI-generated anime horror shorts (16:9, moonlit-blue, guardian-toy-vs-monster, twist ending): write an original story, shot list with timings, character sheet, image + image-to-video prompts, then cut the user's generated clips with synthesized music/SFX using ai-horror-short/assemble.py."
---

# AI anime horror short (no narration, music + SFX only)

Use when the user wants a short in the style of the reference clip they sent ("Sweet Dreams", AI anime horror on TikTok): a cinematic 16:9 anime film where a small guardian protects a sleeping child from a night monster, with a twist at the end. Also for writing prompts for such a film, or assembling clips the user generated.

Reply in Thai. The footage is made by the user in an AI video generator (Kling / Veo / Hailuo / Sora, etc.); this container has no GPU and cannot generate it. Claude writes the plan and prompts, then assembles the clips.

## What the reference does (analyzed from the user's example, 34 s)
- **Format**: 16:9 anime film look, ~33 s, ~12 shots, no dialogue, no subtitles. Music + sound effects carry the story.
- **Look**: moonlit child's bedroom, deep navy/cobalt blue overall, volumetric light from the window, a few warm accents (a nightlight, a glowing eye). Clean anime line art, painterly background, slight film grain.
- **Story beats** (5 acts in 30 s):
  1. *Threat appears* (0–7 s): a hand/fingers from a closet → wide shot of the room: child asleep, monster creeping.
  2. *Danger peaks* (7–10 s): close-up of monster teeth over the child's face → **flash cut**.
  3. *Guardian wakes* (10–17 s): the toy's eye lights up, it moves, it blocks the monster.
  4. *Fight + sacrifice* (17–26 s): close-ups of the fight, the guardian gets hurt (stitches torn/dented), the monster is destroyed → **black screen**.
  5. *Calm + twist* (26–34 s): the child sleeps hugging the wounded guardian, warm and peaceful → cut back to the closet: something's hand comes out again (cliffhanger).
- **Pacing** (cut times in the reference): 2.3 / 7.3 / 9.3 / 10.5 (flash) / 11.3 / 17.3 / 19.3 / 23.0 / 24.7 / 26.3 (black) / 30.3. Shots run 0.7–6 s; short shots sit at the climax, longer ones at setup and calm.
- **Character consistency**: the same few characters (child, guardian, monster) look identical across shots — that is what makes it read as a film, not a montage.

Don't copy the reference's specific characters/story (stuffed bunny with a button eye, etc.). Make original ones in the same genre: different guardian (tin robot, paper crane, night-light, a pet's collar...), different monster, different twist.

## Workflow
1. **Story** (ask only if the user gave no idea): offer 2–3 one-line loglines (guardian + monster + twist). Keep to 3 characters and 1–2 locations.
2. **Shot list** → write `shotlist.json` (see `ai-horror-short/README.md` and `examples/night-watch/shotlist.json`). Rules:
   - 11–14 shots, total 30–40 s; follow the 5-act timing above.
   - Each shot = one clear action. Wide → close → extreme close for escalation.
   - Exactly one `flash` (the moment the guardian wakes) and one or two `black` gaps (before the calm/morning act, before the title).
   - Title card shot at the end (no file, `"text": "..."`), Thai title.
3. **Prompts**: `python assemble.py shotlist.json --prompts` → `<name>_prompts.md`. See `references/prompt-guide.md` for how to write them. Each shot gets:
   - `image_prompt`: first frame (characters named in CAPS from `characters`, camera, light) + global `style` block appended automatically.
   - `video_prompt`: only the motion and camera move, for image-to-video. Generate ≥ dur+1 s so there is room to trim.
   - Tell the user to make a **character reference image** for each character first and use it in every generation (Kling "Elements", Veo/Runway reference image, etc.).
4. **Before the user generates**: render audio only (`--audio-only`) so they can hear the mood, and a placeholder preview if useful (`make_placeholders.py` + `--preview`). Cheap; no real footage needed.
5. **When clips arrive**: put them at `clips/sNN.mp4` (images also work: they get a slow push). For each clip choose `start` (trim in) and maybe `speed` (0.7–1.0 slows AI clips that move too fast). Check with `--stills` (one frame per shot) before the full render.
6. **Full render once**: `python assemble.py shotlist.json` → `<name>.mp4` 1920x1080 30 fps. Then pull 6–9 frames and the waveform to check; fix only the shots that are wrong.

## Sound design (synthesized in `sfx.py`, no downloads)
- Beds: `lullaby` (original music-box tune) → `lullaby_broken` (slows/detunes when the monster touches it) → `tension` (drone + rising tremolo cluster) → `silence` (room tone after the fight) → `warm` (pad for the morning/calm) → `drone` for the twist.
- Hits: `riser` into the flash cut (put it on the shot before, `dur` = that shot's length), `hit` + `shake` on impacts, `boom` on the monster's defeat, `stinger` on the twist reveal, `creak`/`breath` for the closet, `wind_up`/`tick`/`shimmer`/`heartbeat`/`whoosh`/`glitch` as needed.
- The loudest moments: flash, defeat, twist. Keep the calm act quiet; the silence before the twist makes it work.
- `python sfx.py demo.wav` renders every SFX in a row for auditioning.

## Pitfalls
- AI clips often drift in character design: regenerate the drifted shot rather than hiding it.
- AI clips are often too fast or have a morph at the end; trim with `start`/`dur`, the tool holds the last frame if a clip is short and prints a notice.
- Different generators give different colors; the `night_blue` grade + grain + vignette unify them. Use `"grade": "warm_morning"` for the morning shot, `"none"` for the title.
- Don't put text in image prompts (models misspell Thai); the title is added by the tool with the Prompt font.
