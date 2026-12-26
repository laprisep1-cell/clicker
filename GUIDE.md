# Strange history videos: production guide

One true, strange history story per vertical video: 1080x1920, 60 fps, 20 to 32 seconds. The files here are a finished example (the 1904 Olympic marathon). Replace its content, keep its quality.

## Rules
- The narrator is ALWAYS a man: Kokoro voice `am_michael`, speed 1.28. Never a female voice.
- Always music (`music.py`, original and royalty-free). Free tools only.
- ONE storyline with one payoff. Cut every side fact. Something new on screen at least every 1.5 seconds.
- NO channel name, logo, folder card or sign-off. End on the story's last line.
- Check every claim against at least two sources. Theories are called theories. No gore, sexual content, living private people or recent tragedies. No copyrighted characters or logos.

## Files
- `kit.py`: the engine. Do not rewrite it. It adds camera moves, whip transitions, shading, glow, vignette, film grain and captions to every scene by itself.
- `voice.py`: change only the script `S`, one list per scene. Write `1904=nineteen_oh_four` when speech differs from the caption. Makes `vo.wav` and `timing.json`.
- `ep.py`: starts with `from kit import *`, then one function per scene `s0(c,t)`, `s1(c,t)`..., then `run([s0,s1,...])`. `t` is seconds into the scene. `wt(scene,"word",n)` is when a word is spoken; time every reveal to one.
- `sfx.py`: sound helpers. `sound.py`: the cues for this episode, ending in `mix()`.

## Drawing helpers in kit.py
`rect ell poly curve limb text tag rays shadow hit cloudless clouds cloud pine road dust runner bust car dog tree apple bottle skull farm crouch kettle meat vulture face` and the easings `eo back cl`. `curve` needs 1 + 3n points. Most coordinates assume a 1080x1920 canvas.

## Quality bar: every scene needs all of these
1. Foreground, middle ground and background. Never one object on a plain colour, unless it is a deliberate title or reveal, and then use `rays` with motion.
2. Purpose-drawn art for this story: people in the right clothes, real objects, a recognisable place. Draw at least three new props per video. Give characters a face, a clear pose and an action.
3. Outlined shapes, so shading applies. `shadow` under anything that stands on ground.
4. Motion in everything: idle movement, parallax, particles (dust, sparks, steam, confetti, rain).
5. Reveals that pop with `back(...)`, and `hit(t,t0)` with a `thud` sound on the biggest moment or two. Not on every cut.
6. A visual joke or detail that rewards a second look.
7. A sound effect on every reveal, timed to the word.

## Steps
1. `bash setup.sh`, then edit the script and run `python3 voice.py`.
2. Write `ep.py` and `sound.py`.
3. `python3 ep.py stills <12 times across the video>` and look at `sheet.jpg`. Fix empty areas, overlaps, clipped text, misshapen art and anything that looks unfinished. Repeat until every frame would look good as a thumbnail. Do at least two rounds.
4. Keep captions clear at y 1390. Key art between y 200 and 1250, x 70 to 960. Titles and tags at most 880 wide, because the camera zooms in.
5. `python3 sound.py NNN` and `bash build.sh "NNN Title.mp4"` (about 2 to 4 minutes; run it with a long timeout). Check length, loudness near -14 LUFS, and the first and last frames.
