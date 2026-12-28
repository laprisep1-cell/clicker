# Strange history videos: production guide

One true, strange history story per vertical video, told by a furious, swearing narrator who cannot believe how stupid history is: 1080x1920, 60 fps, 33 to 44 seconds, 7 to 9 scenes. The files here are a finished example (Fred, who came first in the 1904 Olympic marathon by car). Copy its tone, calm and timing. Never copy its story or scenes.

## Rules
- The narrator is ALWAYS a man: Kokoro voice `am_fenrir`, acted with the styles below. Never a female voice.
- THE CHANNEL THEME plays in every video: the same song each time, from `music.py`. Never edit, replace, remix or re-seed it. `sfx.py` lowers it under the voice, makes it angry while he yells, drops it in comic pauses, and ends every video on its stomp-stomp. Free tools only.
- ONE simple storyline with one payoff. NO channel name, logo, folder card or sign-off.
- Check every claim against at least two sources. Jokes may exaggerate a feeling, never a fact. Never invent what someone said, felt or did.
- He swears at situations, decisions and bad ideas. NEVER slurs, never insults about race, religion, sex, gender, sexuality, disability or nationality, never sexual swearing about a person, never at the viewer.
- No gore, sexual content, living private people or recent tragedies. Never joke about victims or deaths. No copyrighted characters or logos.

## 0. Simple story test (do this before writing)
Write the story in ONE sentence a 10-year-old would understand and retell: "A guy came first in the Olympic marathon because he took a car." If you can't, pick another story.
- One main character doing one dumb thing. At most one other person or group, called by what they are ("the king", "his boss", "the crowd"), not by name.
- One name at most, and use the first name or the famous name. One date at most. One place at most.
- Straight line in time: he wants something, he does something stupid, it gets worse, payoff. No flashbacks, no politics, no background history, no lists of people, no "meanwhile".
- Each scene shows ONE action you can understand with the sound off.
- Only words a 10-year-old uses (plus the swearing). About 90 to 110 spoken words in total.
- If a fact needs explaining, cut it.

## 1. The first 3 seconds decide everything
- FRAME 1 must work as a still with no sound: ONE big character, face large, in an obviously wrong situation, already moving. A viewer should get it in one second.
- Lead with something everybody knows: a famous person, place, event, animal or object, in everyday words. If the person is not famous, hook with the known thing around them ("Olympic gold", "the Eiffel Tower", "a pirate"), not with their name.
- First line: under 2 seconds, normal words, a known thing plus an absurd fact. Leave the "why" or "how" open.
- Then a short pause and a twist by second 3 ("On rat poison."). By second 5, a second promise that it gets better ("And he wasn't even the worst cheater that day.").
- No date, place name or background in the first 5 seconds. No cut before second 5: add one new thing inside the same shot.
- Title: 4 words or fewer per line, on screen from frame 1. Use `nocap=[0]` so captions don't repeat it.
- Write 5 different hooks, then pick the one a stranger would understand and repeat to a friend.

## 2. Angry and funny
- Character: a guy who starts almost calm, reads the next fact, and loses it. The anger is comic outrage at how dumb or unfair the situation is. He is on the side of common sense.
- Swear often and uncensored: "fuck" or "fucking" in nearly every scene, about 10 to 15 times per video, plus shit, bullshit, damn, hell and ass. Say it and show it in the captions. Put it where the stress naturally falls ("In a fucking MARATHON!"). Vary it. If a swear doesn't make the line funnier or angrier, cut it.
- Keep the big on-screen titles clean. The swearing lives in the voice and captions.
- Rhythm: calm fact, short pause, explosion. Never shout every line: at least a third of the lines are `norm` or `dry`, or the anger stops working.
- The funny word goes LAST. Never explain the joke. One joke every 5 to 7 seconds: rage at common sense being ignored, a rhetorical question ("Who the fuck planned this?!"), repeating a fact because he can't believe it ("RAT fucking POISON!"), sarcasm, calling back an earlier joke at the end.
- At least two jokes are visual only: a reaction face, a bird giving up in the heat, the culprit driving past in the background.
- The last line is the best explosion, and it is true. End half a second after it.
- Cut any line that is only information or that sounds like a textbook.

### Acting the voice (`voice.py`)
Start a line with `{style pause}`. Styles: `mad` furious (adds bigger pitch swings and a growl), `norm` trying to stay calm, `dry` flat and slow, `big` fake excitement, `fast` for rattling off a list. Keep `mad` lines short and end them with an exclamation mark. Write one or two stressed words per video line in CAPITALS. The pause is silence BEFORE the line, 0.25 to 0.45 seconds before a punchline. The music drops out in pauses of 0.28 or more. Use at most five of those, or they stop being funny.
Write `1904=nineteen_oh_four` when speech differs from the caption.

## 3. Calm visuals
- ONE thing to look at. Per shot: one main character or object, at most two others, large and sharp.
- EVERYTHING behind the subject goes through `soft(c, draw, "key")`: simple big shapes, muted and blurred. Two or three shapes are enough: sky, one landmark, ground. No birds, wires, windows, signs, texture or bystanders with faces. Use `spot()` to lift the subject.
- No foreground row of heads, fences or props. Empty space is good, including the bottom third.
- Keep the fine detail for the main character and the one important object.
- ONE piece of text at a time besides captions. Remove the old one when a new one arrives.
- ONE movement at a time. The subject moves, the rest stays still. A new thing every 2 to 4 seconds, not faster.
- Clean cuts by default. At most one whip pan (`whip=[n]`), `hit(t,t0,14,0)` for a small shake on the 3 or 4 biggest outbursts, no flashing.
- 3 or 4 main colours per scene. The brightest colour belongs to the subject.
- Hold still during a comic pause, so the face does the joke.

## Files
- `kit.py`: the engine. Do not rewrite it.
- `voice.py`: change only the script `S`. Makes `vo.wav` and `timing.json`.
- `ep.py`: `from kit import *`, backdrops, one function per scene `s0(c,t)`..., then `run([s0,s1,...], whip=[..], nocap=[0])`. `wt(scene,"word",n)` is when a word is spoken; time every reveal to one.
- `sfx.py`: sound helpers, including `scratch trombone boing plop crickets ding thud pop`. `sound.py`: this episode's cues, ending in `mix()`. One sound per joke, no more.
- Drawing helpers: `rect ell poly curve limb text tag rays shadow hit soft spot cloudless pine dust runner bust car dog tree apple bottle person fist shoe line bez dk wood` and the easings `eo back cl`. `runner` takes `shirt hat num mood must pants hair skin arms`; mood 0 happy, 1 worried, 2 dizzy, 3 asleep. `bust(..., mad=True)` is angry.

## Steps
1. `bash setup.sh`, write the script, run `python3 voice.py`.
2. Write `ep.py` and `sound.py`.
3. `python3 ep.py stills <12 times, including 0, 0.5, 1, 2 and 3>` and look at `sheet.jpg`. For each frame ask: where does my eye go first? If there are two answers, remove something. Fix clipped text, overlaps and misshapen art. Do at least two rounds.
4. Captions sit at y 1390. Key art between y 200 and 1290, x 70 to 960. Titles at most 880 wide.
5. `python3 sound.py` and `bash build.sh "NNN Title.mp4"` (about 2 to 4 minutes; use a long timeout). Check length, loudness near -14 LUFS, and the first and last frames.
