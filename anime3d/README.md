# 3D anime fights (third style)
Cel-shaded 3D fights with our **own invented** fighters (never copy a real anime character). `engine/engine.js` = fighter rig, hair, world,
aura, effects; `engine/cast.js` = the fighters (Jaro, Vorrak); `pieces/<name>/scene.js` = the shots, timed on the spoken words.
```
source cloud/env.sh; (cd anime3d && npm install)
python cartoon/voice.py anime3d/pieces/copycat                       voice and word times
node anime3d/render.mjs still copycat 0.5,2.2,5.0 /tmp/s.png 6 0.3   look at single moments
node anime3d/render.mjs export copycat /tmp/silent.mp4 2             about 5-6 minutes for 22 s (also writes the music)
python anime3d/audio.py copycat /tmp/silent.mp4 out.mp4 impact@0.0 zap@0.5 zap@1.2 whoosh@1.8 step@3.1 step@3.32 step@3.54 step@3.76 zap@4.0 whoosh@4.12 impact@4.68 whoosh@5.45 zap@5.7 whoosh@5.8 impact@6.22 charge@6.9 charge@7.45 zap@8.1 zap@8.6 impact@9.26 land@9.7 down@13.0 hush@13.0-16.9 down@14.9 whoosh@16.8 boom@17.09 boom@17.33 whoosh@17.4 ping@18.45 ping@20.7
```

`pieces/PLUS-ONE-SERIES.md` = the plan of the 5-part series (part 1: `plusone-1`, its sounds are in `sounds.txt`). `engine/poses.js` = ready-made
poses, `makeTown` = the anime town (`evil`, `crack` open the sky), `FX.level` = the level badge. Long exports (40 s = 11 minutes): run in the background.
