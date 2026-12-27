# Town picture kit

Rules: `RULES.md`. Steps and lessons: `PIPELINE.md`. Briefs: `briefs/` (start from `_TEMPLATE.md`).

## One town
1. Write `towns/<town>.json` from the brief (example below).
2. `run.py layout <town>`: look at `towns/_layouts.png`. A town whose composition fails stops here, before the graphics card is used.
3. `run.py draw <town>`: look at `towns/<town>/choose.png`. Count the people and look for invented or lost things. Write `base` and `parts` in `picks.json`. The "keeps layout" number is only a hint: in the wharf test it favoured a version with a fourth person.
4. `run.py close <town>`: look at `towns/<town>/close.png`. Pick the close-ups with light faces and no stray poles, and add `main` and `side` to `picks.json`.
5. `run.py finish <town>`: look at `towns/<town>/review.png`, up close.
6. A person's review, before the picture goes anywhere.

Name several towns at once to run a batch. `run.py status` shows where each town is.

## picks.json (only what differs from the suggestion)
```json
{"base": "v13", "parts": [["v11", [552, 60, 1010, 340]]], "main": "m22", "side": false, "ink": "i44"}
```
- `base`: the version the picture starts from. `parts`: areas taken from other versions, as a box or a list of points, in 1536 x 576 units.
- `main`, `side`: which close-up of the front people to set in; `false` keeps the base.
- Any step can be run again after changing the picks; only what depends on the change is redone.
- `ink`: which re-inked picture to use. `ink_parts`: `[["i43", [x0, y0, x1, y1]]]` takes a box from the other one.
- `clone`: `[[x0, y0, x1, y1, dx, dy]]` covers a small fault with that box moved by dx, dy. Its edges can show after inking; use it in the sky or on loose grass only.
- `line`: `[[width, [x, y], [x, y]]]` draws a thin line, such as a lead rope.
- `main_only`: `["firewood"]` uses the close-up for those people only.
- A part named `"layout"` takes that area from the plain layout drawing.

## Redrawing one spot
`patch.py JOBS.json` redraws a box, enlarged, and saves it as a version that `parts` can use. About 25 s a spot. Look at `towns/_patches.png`.
```json
[{"town": "prescott", "name": "y9", "from": "layout", "box": [520, 326, 915, 474], "text": "two oxen under a yoke ...", "strength": 0.54, "seed": 8}]
```
Start names with a letter other than `v`: the runner checks the contents of those files, so changing one redraws what depends on it.

## Settings file
| Field | Meaning |
|---|---|
| `id`, `name` | the file name without `.json`; the town's name |
| `scene` | street, gulch, fort, plaza, depot, logging, wharf, range, orchard, lumberyard, ford, harvest, tideflat, acequia, bluff_ford, falls, fish_wharf, ravine, or one of the later types listed under Files (`more6.py` to `more8.py`) |
| `mirror` | true flips the layout left to right. Use it on about half the towns of one type |
| `seed` | another number gives other grass, trees and clouds. Give every town its own, or the skies come out alike |
| `options` | buildings and land for the scene type; each function in `scenes.py` lists its own |
| `foreground` | up to 3 people: `pose`, `slot` (main, main2, side), `text`, and if needed `at` [X, Z] and `face` (1 right, -1 left) |
| `background` | [name, X, Z]: walk, gentleman, stand, woman, soldier, pack_mule, cart, rider, wagon, open_wagon |
| `extras` | [name, X, Z]: barrel, crates, lumber, logs, cattle, stump, water_tank, church, blockhouse, trunk, tent, pine, bucket, pay_dirt |
| `text` | the place in words, left to right as seen in the finished (mirrored) picture |
| `ground`, `far_text` | the ground under the front people; what is far away |
| `ink_seed`, `ink_text` | optional: another pair of inkings (43 is the default; 45 gives `i45` and `i46`), and one more instruction for the inking step |
| `cars`, `cars_from` | standing freight cars, for the street and depot types. There is no engine option (see `RULES.md`) |

X is metres right of the middle of the view, Z is metres away. Front people stand at Z 17 to 18.

Buildings for `right` and `left`: saloon, store, cabin, hotel, gable, livery, brick2, brick3, frame3, barracks, officers, tent, adobe, adobe_long, adobe2, outfitter, arcade, stone2, and `gap` for an opening.

## Examples
`examples/` holds one settings file per scene type and `scene_types.png`. They are nameless test scenes, not towns. The `demo-*` ones have no wording, so they only go as far as the layout; `test-gulch.json` and `test-wharf.json` run all the way.

## Files
- `engrave.py` line engine; `kit.py` drawing kit (land, trees, buildings, boats, rail, people); `scenes.py` the scene types; `layout.py` draws one town
- `more.py` extra buildings, land and people added for the first five towns; `patch.py` redraws single spots
- `more2.py` pieces for the second batch: arcade, outfitter shop, fire tower, broken adobe wall, saguaros, ramada, earth levee, clay bluffs, stern-wheel boat, ox wagon, sack piles, hand truck. New options in `scenes.py`: street `ridge`, `hitch`, `helena`; plaza `ridge`, `old_wall`, `ramada`, `saguaros`, `palo_verdes`; wharf `landing`
- `more3.py` pieces for the third batch: sheep and dog, roundhouse, mill stack, apple trees, open ditch with sluice gate, cottonwoods, V flume, firewood rick, cathedral, market stand, ox cart, Tabernacle, poplars, garden wall, hay wagon. New scene types `range`, `orchard` and `lumberyard`; new options street `salt_lake` and plaza `san_antonio`
- `more4.py` pieces for the fourth batch: shallow river with sand bars, willows, field wall, grape vines, rider on a burro, big clouds, stubble, wheat shocks, harvest rack, telegraph poles, long pier, white hall with cupola, fir woods, oyster shells, burden basket, track bumper, stagecoach with four horses, oaks, gravel humps, log printing house, wheelbarrow, sweeper. New scene types `ford`, `harvest` and `tideflat`; new options depot `coach_stop` and street `virginia`
- `more5.py` pieces for the fifth batch: long escarpment, twin-towered adobe church, flat adobe house, corn, chile rows, shepherd boy, pecans, limestone bluff, two-story courthouse, longhorns, drover, stepped falls, ledge rocks, willow basket trap, salmon rack, mat lodge, dip netter, houses on a rocky hill, felucca, net rack, net menders, stamp mill, sagebrush, crate mule. New scene types `acequia`, `bluff_ford`, `falls`, `fish_wharf` and `ravine`
- `more6.py` pieces for the sixth batch: sailing ship at any angle, iron truss bridge, timber trestle, high-sided freight wagon with animal teams, natural mountain peaks, soft hills, forest hills, iron stack, board stacks, plank platform. New scene types `redwood_wharf`, `railhead`, `bridge_landing`, `freight_road` and `orange_grove`
- `more7.py` pieces for the seventh batch: long pile bridge, deep wagon ruts, plank gate, trough, coal heap, wheelbarrow, open saw shed, stone or brick roundhouse with arched doors, coaling stage, broken chimney, mounted riders. New scene types `prairie_bridge`, `cattle_pens`, `mill_road`, `coal_yard` and `old_post`
- `more8.py` pieces for the last eight towns: stern-wheel boat at any angle, wharfboat with ramp, dugout canoe, rope-ferry scow, basalt steps, wool sacks, juniper hills, two-storey depot, grain warehouse, small stamp mill, threshing machine, horse sweep, straw heap, adobe on a bluff. New scene types `rail_shops`, `ore_road`, `wharfboat`, `threshing`, `mill_cove`, `grain_wharf`, `levee` and `rope_ferry`
- `"focus": "main"` in a settings file centres the composition check on the first main figure alone
- `"side_left": true` says that the lone person stands at the left of the picture and the main ones at the right. Without it the drawing step swaps their jobs
- for a mirrored town, write `text` for the finished picture: a river described on the wrong side turned into a wall
- `..\tools\joinprev.py TOWN ...` shows the joined picks without the graphics card; `..\tools\crops.py TOWN x0 y0 x1 y1 v11 v12 ...` compares one box across versions; `..\tools\setpick.py TOWN key=json ...` sets fields in `picks.json`; `..\tools\inkcrop.py OUT TOWN x0 y0 x1 y1 ...` compares one spot in both inkings
- `thresher` takes a size `S`; the `threshing` scene takes `sweep: false` (no horse sweep) and `right_side`
- `picks.json` may have `"land"`: polygons (1536 x 576) over bare hills that rise above the horizon, so that `tone.py` rules no sky lines there. It works at once on the inked picture; the ruling in `base.png` follows only when the base is built again
- wharf `landing` with `packet: false` gives an empty river
- after changing kit code, run `run.py layout <town> --redo`: the runner only notices changed settings
- `sawn` in `kit.py` draws log ends with uneven rings; `ponderosa` in `more.py` draws tall bare-trunked pines; `too_round` in `check.py` rings any near-perfect circle in pink
- in `picks.json`, `ink_clone` covers a small blemish on the finished ink with a nearby oval
- in `picks.json`, `ink_water` cuts level strokes into a river or wet flat that the inking bleached, and `ink_slope` replaces stray sky lines on a hill with grass strokes; both are in `water.py`
- `coachwheel.py` cuts a wooden coach or wagon wheel into the inked picture; use it for big wheels seen from the side, which the inking makes compass-round with tyres like rubber
- `check.py` art check; `tone.py` toning before and after the re-ink; `ink.txt` wording for the re-ink, `ink_wharf.txt` for wharves (a file named `ink_<scene>.txt` is used for that scene type); `run.py` the batch runner
- `approved.json`: fingerprints of the approved pictures. The runner warns if one ever changes. Approved towns are skipped by every command except `status`. `approved_unpublished.json` does the same for finished towns that you keep out of git.
