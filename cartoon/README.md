# Cartoon videos (second style)

2D cartoon Shorts, drawn in a headless browser. `kit/` is toon-pov by Haider Farooq (MIT, see kit/LICENSE), with one
change: `TOON_CHROME` lets it use the browser of a cloud session (started without its sandbox, only for our own pages).

```
source cloud/env.sh; export TOON_CHROME=$(which google-chrome); (cd cartoon/kit && npm install)
python cartoon/voice.py cartoon/pieces/<name>                          voice and word times
node cartoon/kit/tools/render.mjs still cartoon/pieces/<name> shots /tmp/sheet.png --scale 0.2 --cols 9
node cartoon/kit/tools/render.mjs check cartoon/pieces/<name>          text must PASS; cut-off people are fine only in queues
node cartoon/kit/tools/render.mjs export cartoon/pieces/<name> out.mp4 --workers 3     about 3 min for 49 s of video
```

How to write scenes: kit/SKILL.md. Complete example with our own characters, street and shop: pieces/soup-shop.
Numbers in the narration must match what is on screen (forty bowls = 40 bowls drawn).

## What the stories should be like (the channel owner's wish)

Same look as soup-shop, but bolder stories that pull people in:
- **Build it:** a famous building or thing, as a chain of problem -> fix -> next problem; the name comes at the end (pieces/tallest-tower).
- **Who is it:** the life of a boy or girl, told without the name until the last line.
- **How it was invented:** a problem, failed tries, the idea.
Look facts up first. Something goes wrong within the first 5 seconds, and every fix brings a new problem.
