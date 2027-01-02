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
- **It gets out of hand (the owner's favourite, see pieces/one-drop):** "So you ... But now ..." again and again, each fix makes a
  bigger problem, from one tiny thing to something absurdly huge. About 150-200 words, one new picture every 2-3 seconds,
  no greeting, fast voice (1.15-1.18). Last beat: a quiet moment, then the cause was tiny and there all along.
  Hide a clue in the picture. Always our own story, never retell somebody else's video.

Sounds: `python cartoon/sfx.py in.mp4 out.mp4 drip@0.42 horn@28.6` mixes small self-made sounds in.

## Detailed pictures (the owner asked for this: never a plain green area)

`kit/engine/scenery.js` (our own addition) has sky, ridges, meadow, wheat, grassFront, gumTree, farm, windmill, fence, emu, dust;
import it at the top of story.js: `import { sky, ridges, meadow } from '/engine/scenery.js'`. Every outdoor shot gets
sky + ridges + meadow + something in the middle distance + grassFront. Add new scenery there so later videos can use it.
Rooms need the same care (texture, things on shelves and walls). Example: pieces/bird-war (a true story; facts looked up first).

Coast and fossils (added with pieces/monster-girl): sea, beach, cliff, ammonite, ichthyoBones, plesioBones, pteroBones, ichthyo, ptero,
underwater, elm, cottage, smoke, bolt, terrier, oldRoom, picture, museumHall. `sky` takes `cols` and `top` for a stronger blue near the
horizon. Second change to the kit: `hat: 'bonnet'` in kit/engine/kit/char.js.

Home, town and planet (added with pieces/wobbly-table): homeKitchen, homeHouse, roundTree, chicken, friedEgg, penguin, camel, cactus,
dunes (`snow: true` = snowfield), space, planet (the Earth with a face), bulldozer, bigFan, rocketShip, spiritLevel.
Look at the last words of every line in voice.json: if a word lasts under 0.02 s, correct its times by hand, or its caption never shows.

Mountains, beavers and parachutes (added with pieces/sky-beavers): peaks, pine, pineWood, beaver (up / four / swim, moods, `pilot: true`),
beaverHead, parachute, beaverBox (`open: 1` = flat on the ground), branchBox, mule (`buck: true`), propPlane, stickDam, gnawedTree;
rooms: workshop, planeCabin, archive.

Italian square and cut-open ground (added with pieces/falling-tower): pisaSquare (whole backdrop), pisaTower (`n` storeys, `lean`, `bend`, `mood`,
`ivy`, `found`, `bands`), pisaPose, thingFace (a face for any thing), duomo, baptistery, cypress, umbrellaPine, townWall, footSoil, woodCrane,
bellShape, leadStack, soilCut (ground in section; `dry`, `frost`), worm (`helmet: true`). Callouts need y 0.145 or lower to pass the text check.

Beetles, a sea voyage and the Galapagos (added with pieces/beetle-boy): beetle (moods, `kick`, `walk`, `hat`, `bag`), oakWood (whole backdrop),
fern, bigLog, rat, tallShip, quay (whole backdrop, `ship: fn`), tortoise (a rider's feet go 42 above its feet), finch (`beak` big / thin / hook / small / 0..1,
`fly`, `hop`), lavaShore (whole backdrop), barnacle (`face`), roast; emu takes `rhea: true`. Captions need y 0.77 or less to pass the text check.

Echo and night (added with pieces/echo-power): kidRoom (whole backdrop; `bed`, `light`, `poster: false`), echoDark (darkness that a click lights up:
list of `{ t0, x, y, col, v }`), starEyes (nova's eyes in the dark), bat (`hang`, `click`, moods), cat, armchair, floorLamp, nightValley (whole backdrop),
mazePlan + mazeWalls, scanRoom, brainSide (`hot`). `post: true` on S.draw keeps big words bright in dark looks. New sounds: tongue, deep, shhh (a real
short echo that changes with the distance). Kokoro spells "shhh" letter by letter: use the sound instead.

Glasses, moon, wolves (added with pieces/lost-glasses): a person takes `glasses: 0` (pushed up on the head) .. `1` (in front of the eyes), also a function
of the shot time, with pose `specs` (`y: -14` top of the head, `0` eyes). nightSky (bright cartoon night: stars, ridges, meadow), bigMoon (`rope`, `hollow`, moods), ropeTo, bigFish
(`hat`, `bag`, moods), whale, wolf (`sit` / `howl` / `dance`, `shades`), cityBus (`people`, `driver`, `sign`), drySea (whole backdrop), octopus, discoBall, discoLights,
sock, rubble, livingRoom (whole backdrop, `night`); cat takes `look`, `mood: 'bored'`, `point`. New sound: howl. In `split`, "You" also finds "you": count every match.
Use `turn`, not `turnHead`, at the very start of a shot (turnHead alone crashes).

Open sea and bath toys (added with pieces/duck-army): swell (whole sea in rows of waves, `items` float between the rows), stormClouds, bathToy (duck / beaver / turtle / frog,
moods, `fade`, `hat`, `arms: 'crossed'`), seaContainer, containerShip (`n` containers left, `rot`), gull, noteBottle, carton (`soggy`), pacificMap + mapXY (lon 0..360, lat) + mapPin,
oceanLab (whole backdrop, `pins`), desk, oldComputer (`screen: fn`), iceberg, polarBear, aurora, bathRoom (whole backdrop), bathTub (`inside: fn`). White lab coat: `colors: { coat: '#f3f6f8', sleeves: 'coat' }`.

Giant statue, old cities and the harbour (added with pieces/giant-arm): libertyArm (`on: fn` = people on the balcony), libertyHead (`bust`, `peep: (i, g)` = somebody in crown window i), libertyStatue
(`arm/head/tablet/robe: false`, `k` = skin growing over the bones, `headDy`), all with `green: 0..1` and the moods of thingFace; ironBones (`k`), stonePedestal (`k`), houseRow ('ny' / 'paris'), gasLamp,
cityPark (whole backdrop; `style`, `season` 0 / 1 / 2 = snow), oldHarbor (whole backdrop), parisRoofs, shipBox (`eyes`, `snow`), pigeon (`fly`, `hat`), copperCoin, miniFolk (small people for crowds, balconies and ropes:
`cheer`, `hang`, `wave`, `bust`). `dunes` takes `cactus: false` (no cactuses in Egypt). Never put a red forbidden sign over a person, only over the thing.

Old Denmark, duckling and swan (added with pieces/sleeping-note): duckling (moods, `walk`, `flap`, `swim`, `hat: fn`), farmDuck (`laugh`, `scarf`), swan ((x, y) = waterline, `wings` 0..1), gableRow (colourful town houses), cobbles,
daneStreet / daneHarbor / theatreStage / pondSide (whole backdrops), schoolRoom (`board: fn`; leave it empty when a callout is shown, it lands on the board), brickManor, noteCard (`rows`, `red`, `pin`). New noses `giant` and `huge` in kit/engine/kit/char.js.
All persons with the same `seed` blink at the same shot time: pick a seed that first blinks after 2 s (here 'hans18'), or the eyes are shut in every short shot.
Kokoro and the word times like American spelling ("traveled", not "travelled").
