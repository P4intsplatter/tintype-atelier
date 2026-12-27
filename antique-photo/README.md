# Antique photographs from the finished engravings

Run `python setup_python.py` in the top folder once; after that any Python starts these. The engravings are only read, never changed.

1. `photo.py render TOWN ...` redraws each engraving as a photograph into `raw/`, about 37 s each. `--seed N` makes another try. It waits its turn for the graphics card with the engraving kit.
2. `photo.py tone TOWN ...` gives it the shared brown: `toned/` (full size) and `game/` (800 x 300 WebP under 60 KB).
3. Look at `toned/TOWN.png` at full size. `photo.py sheet NAME TOWN ...` puts engraving and photo side by side; `crop.py OUT x0 y0 x1 y1 TOWN ...` zooms in on one spot of both; `tries.py OUT x0 y0 x1 y1 TOWN SEED ...` compares several tries.
4. `photo.py overview` makes `review/all.png` and checks every size.

## Changing one spot of a finished picture
`spot.py try JOB.json` redraws one box of the finished engraving, enlarged, in several tries; `spot.py place JOB.json SEED` pastes the chosen one back and leaves every other pixel alone. Then render the photo again **with the same seed** (`picks.json` names it): the rest of the photo stays as it was. `spots/yankton_stacks.json` is a worked example.
- Taking something away works from words alone (the example, Yankton's smokestacks).
- Putting in something with working parts does not: words alone gave the Walla Walla wagon six wheels. Draw it with the kit first, lay it on the cleared ground, and let the model finish it.
- Yankton and Walla Walla were changed this way, so `run.py finish` on them would bring the old drawing back. Yankton's old one is kept as `yankton_with_stacks.png`, for the example.

`wording.txt` is the instruction for every town. `extras.json` adds a sentence or two for one town; set it with `words.py TOWN "sentence"`. `picks.json` says which try is used.

## Learned
- Say where the water is and where the dry ground is. "A calm river under the bridge" put the men of Omaha in the river; "behind, under the bridge" and "the foreground is a dry sandy bank" fixed it.
- Name a thing that has lost its meaning: a straw heap became a plastered mound, and cattle got horses' heads, until the sentence named the straw and the long horns.
- Do not describe a small person's clothes at length. The Fort Kearny soldier grew larger and wore a modern officer's cap, then a beret. Say as little as possible and try other seeds.
- Count people again: one barrel in Omaha became a man's head.
