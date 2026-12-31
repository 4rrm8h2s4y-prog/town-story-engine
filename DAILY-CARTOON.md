# One new cartoon video, start to finish (cloud session)

The second daily video of the channel **Tiny Town Tales**. The owner is not watching: make every choice yourself and do not
ask questions. Talk to the owner in **simple German**; everything in the video is **English**. No Roblox look here.

## 1. Set up
```
bash cloud/setup.sh --cartoon && source cloud/env.sh
```
Run `source cloud/env.sh` again in every new shell. Read `cartoon/README.md` and look at `cartoon/pieces/bird-war/story.js`
(the quality the owner called perfect) and `cartoon/pieces/one-drop/story.js`. Scene commands: `cartoon/kit/SKILL.md`.

## 2. Idea
Read `my-videos/used-cartoons.json` (and `used.json`): never reuse an idea. Take the format after the last one:
- **chaos**: "So you ... But now ...": one tiny problem, every fix makes it far bigger and more absurd; the cause was tiny all along.
- **true-story**: something that really happened and sounds impossible (history, animals, accidents, mistakes).
- **build-it**: how a famous building or an invention came to be: problem -> fix -> next problem; the name comes late.
- **who-is-it**: a life told as a child who fails or is laughed at; the name only in the last line. Only historical people who died
  long ago, or famous old story characters (then say that they are made up). Draw them as our own simple cartoon person.
- **anime-power** (the owner's wish of 2026-12-31): an anime-style superpower that is real: hero shows it -> true science (a study, a
  number) -> how to train it at home -> the viewer does it during the video. Example: `cartoon/pieces/memory-power` (heroine `nova`,
  `powerSky`, music mood `hero`). **Only our own heroes and powers:** never draw, name or imitate characters, techniques, logos or
  music from real anime. Only harmless training (memory, focus, balance, reaction, hearing), no holding breath, no pain, no danger.

At most 3 trend searches (Firecrawl) to learn what pulls people in; never copy an idea, title, script or character. Think of 10 ideas,
drop the first 5, take the best. True formats: check every fact with two reliable sources and keep the links; if a fact is not
certain, leave it out. Kid-safe: no blood, no injuries, nobody dies on screen. No living people, brands, logos or known characters.
Jokes come from what people do, never from where they are from.

## 3. Script
40-55 seconds, 155-200 words, 10-12 lines, line speed 1.1-1.18 (`voice.py` adds the fast tempo by itself and must print 215-240 words
a minute). The owner wants it **fast, so that nobody skips**: no filler words, no slow start, no pause except one before the final twist. The first sentence is already strange or wrong. Something goes wrong within
5 seconds. Every line changes something. End with a surprise or a joke that makes people start the video again.

## 4. Pictures
A new picture every 1.5-2.5 seconds (22-28 shots), and the camera or something big moves in every one. Everything a line names is on screen, and numbers match what is drawn.
**Never a plain area:** outdoors sky + ridges + meadow + something in the middle distance + grassFront from
`/engine/scenery.js`; rooms get texture, shelves and things on the walls. New animals and scenery go into `scenery.js`, so the
collection grows. People move and react in every shot (expression, pose, look, walk): nobody just stands there.
Different places, times of day and camera distances. Big words on screen only where they cover nothing.

## 5. Build
```
mkdir -p cartoon/pieces/<name>/voice      # piece.json, voice/script.json, story.js: copy the shape from bird-war
python cartoon/voice.py cartoon/pieces/<name>
node cartoon/kit/tools/render.mjs still cartoon/pieces/<name> shots /tmp/sheet.png --scale 0.25 --cols 9
node cartoon/kit/tools/render.mjs check cartoon/pieces/<name>
node cartoon/kit/tools/render.mjs export cartoon/pieces/<name> /tmp/raw.mp4 --workers 3      # 3-6 minutes
python cartoon/sfx.py /tmp/raw.mp4 "/tmp/<name>.mp4" bang@12.3 ...                            # 2-6 fitting sounds
```
LOOK at the sheet and fix everything that is cut off, covered, empty, too dark or unclear; draw the sheet again until it is good.
The text check must PASS. After the export make a sheet from the finished file and look at it too: 1080x1920, sound, 38-60 s.
Voice (`am_michael`) and captions stay the same in every video.

## 6. Hand it over
1. Add the video to `my-videos/used-cartoons.json` (date, format, title, idea). Commit that file, the new folder in `cartoon/pieces`
   and new scenery, and push to `main`. Never commit videos (except through `cloud/share.sh`), keys or settings.
2. Send the video to the owner, named after the title, with title (at most 60 characters), description with 3 hashtags and, for true
   stories, the source links. Say in one line that nobody has listened to the sound yet.
3. **Upload to YouTube** with the Zapier connector, only if the task's own text asks for it: the same steps as in `DAILY.md`,
   section 6, point 4, with the finished file. Always `bash cloud/share.sh --remove` afterwards.

## 7. The stock (extra runs at night)
The owner wants finished videos waiting on YouTube, and they go public by themselves (DAILY.md, automatic publishing). Before making a video for the stock, count
what is waiting with one Zapier call: `make_api_get_request`, url `https://www.googleapis.com/youtube/v3/playlistItems`, querystring
`part=snippet,status,contentDetails`, `playlistId=UUd-ut5MgLbs0cKQ2vdAJ2yQ`, `maxResults=50`. Private videos count, except "Test - Leo".
The answer also shows the channel name (Tiny Town Tales), so `find_channel` is not needed.
**14 or more waiting: make nothing**, say so in one line and stop. That is a week of videos.
