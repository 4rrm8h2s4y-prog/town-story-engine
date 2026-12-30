# One new video, start to finish (cloud session)

For the channel **Tiny Town Tales** (@thetinytowntales). The owner is not watching: make every choice yourself and do
not ask questions. Talk to the owner in **simple German**; everything in the video is **English**. This file replaces
"show the user and wait for a yes" in the skills. Everything else in CLAUDE.md and the skills applies.

## 1. Set up (about 3 minutes)
```
bash cloud/setup.sh && source cloud/env.sh
```
Run `source cloud/env.sh` again in every new shell. Always work from the project folder.

## 2. Pick format and idea
Read `my-videos/used.json` and `my-notes/what-works.md`. Take the format after the last one: town -> fact -> legend -> town.

- **town**: "In this town, <strange rule + what happens if you break it>." Use the `town-story-scripts` skill.
  Two moods, take turns: **funny** (a silly rule, one joke per sentence) and **mystery** (a calm world with one forbidden
  thing; someone breaks the rule, finds one clue after another, learns that the rule was protecting everybody, and the last
  sentence stops at the scariest moment). Mystery stays kid-safe: shadows, lights and sounds, never blood or injuries.
- **fact**: a surprising, true "why" question told as a funny story in the same town. Somebody does something that looks
  stupid, everybody laughs, a problem comes, the stupid idea saves the day, one sentence gives the real reason with an
  everyday comparison. The people are invented, the fact is true: check it with two reliable sources and keep the links.
- **legend**: a dramatic rise, fall and choice in the world of sport, music or adventure, told by an **invented** person
  ("In this town, football is in your blood..."). No real people, clubs, logos or records.

**Trend check first (at most 3 searches):** look up which "In this town" / Roblox story or "why" Shorts are doing well
right now (Firecrawl `youtube-com videos/search_videos` or a web search; ignore anything older than a month). Write down
two things: which topics and openings pull views, and which ideas are already used up. Learn the pattern, never copy the
idea, title or script. If the search does not work, skip it.

Think of 10 ideas, drop the first 5, score the rest, take the best one that is not in `used.json`. Never copy a script,
character or line from another video. Kid-safe. Jokes come from what people do, never from where they are from.

## 3. Script: 35-45 seconds, 150-190 words, 20-26 short sentences
Shorter than the skill suggests on purpose: drawing takes 45-60 minutes here. The owner wants a fast pace, so that nobody skips:
no filler words, no slow start, a cut at least every 2 seconds, about 240 words a minute (`voice` prints words and seconds). Only use places, props and actions the
engine already has (`bounce/STORY_PIPELINE.md`).

## 4. Build
```
python make_video.py new <name> --text "<script>"
# write bounce/clips/<name>/plan.json  (format: top of bounce/tools/plan_story.py, example: examples/demo/plan.json)
python make_video.py voice <name> --target 40
python make_video.py check <name>             # repeat until 0 problem(s)
python cloud/render.py <name> --stills        # then LOOK at bounce/clips/<name>/stills.jpg and fix what is wrong
python cloud/render.py <name>                 # run again until it says DONE (10 minute command timeout)
```
Do not use `preview` or `final`: they are far too slow without a graphics card.
Voice, music and captions stay as they are in `cloud/settings.json`, so every video sounds the same.

## 5. Look at the result
Look at `sheet_*.jpg` in the clip folder. Fix a bad beat in plan.json, then `python cloud/render.py <name> --redo <beat>`.
Check that `out.mp4` is 1080x1920, has sound and is 30-60 seconds long.

## 6. Hand it over
1. Add the video to `my-videos/used.json` (date, format, title, idea). Commit only that file and push it to `main`.
   If pushing is not possible, say so and go on. Never commit videos (except through `cloud/share.sh`), keys or settings.
2. Send `out.mp4` to the owner, named after the title, with: title (at most 60 characters), description with 3 hashtags,
   and for a fact video the two source links.
3. Say in one line that nobody has listened to the sound yet: the owner should watch it once before it goes public.
4. **Upload to YouTube** with the Zapier connector, only if the task's own text asks for it:
   - `bash cloud/share.sh bounce/clips/<name>/out.mp4` prints a temporary `URL=...`
   - Check with `find_channel` (empty params) that the connected channel is **Tiny Town Tales**. If not, do not upload.
   - Run `upload_video` (app `YouTubeV4CLIAPI`) once with title, description, video = that URL, default_language `en`, and
     the privacy_status, made_for_kids and notify_subscribers values from the task text.
   - **Automatic publishing** (the owner asked for it on 2026-12-30; only if the task text says so): videos go public by themselves at
     07:00 and 19:00 German time, one per slot. Find the taken times first with `make_api_get_request`: `playlistItems` (part
     `contentDetails,status,snippet`, playlistId `UUd-ut5MgLbs0cKQ2vdAJ2yQ`, maxResults 50) for the ids of the private videos, then
     `https://www.googleapis.com/youtube/v3/videos` (part `status,snippet`, id = those ids, comma separated) for their `publishAt`.
     `python3 cloud/next_slot.py <taken times>` prints the next free one. Give it to `upload_video` as `publish_at`, together with
     privacy_status `private` (YouTube switches it to public at that time). Then read the video's status once and check `publishAt`.
     If YouTube refuses the time or it is not saved: upload privately without it (never a second copy, never `public`) and tell the owner
     that he has to publish this one himself.
   - Because nobody checks the video before it goes public: look at every shot very carefully, and check again that all facts are right
     and that nothing in it is unsafe for children. If in doubt, upload it without a time and say why.
   - Never repeat an upload that may have worked: look with `find_channel` (videoCount) or in the result first.
   - `bash cloud/share.sh --remove` afterwards, also when the upload failed. Give the owner the YouTube link.
   - **Upload limit:** Zapier's free and trial plans allow 5 YouTube uploads in 24 hours. The error is "This action has been throttled".
     Then check that nothing arrived, wait 10 minutes and try once more. If it still fails, do not keep trying: send the owner the file
     and tell him in simple German that today's limit is reached and that he can upload it himself in the YouTube app.
