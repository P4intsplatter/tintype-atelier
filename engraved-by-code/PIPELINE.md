# Working notes: how the pipeline grew, and what each round taught

The short version is `RECIPE.md` in the top folder; the rules are in `RULES.md`. This first part describes Galveston, drawn by its own scripts in `galveston-v2`. The batch runner came after it.

1. **Brief** (`briefs/<town>.md`, by hand). Facts with sources, viewpoint, landmarks with sizes, a must-survive list, what is unconfirmed. In-game text is not touched.
2. **Composition plan** (`plan.json`, by hand). Focal point on a thirds or golden point, up to 3 foreground figures, one vanishing point, lead lines.
3. **Code layout** (`galveston2.py`, 5 s). Everything drawn in metres in one 3D space, so scale and perspective are right by construction.
4. **Art check on the layout** (`artcheck.py`, seconds). Fix composition here, before any image model runs.
5. **Z-Image pass** (`galveston2_mix.py`, about 20 s each, 6 versions, strength 0.42 to 0.5). Turns stiff code shapes into real-looking ships, buildings, people and animals. The prompt describes the scene.
6. **Join the best parts** (`galveston2_compose.py`, seconds; choosing is by eye). Only from Z-Image versions of the same layout, so parts line up and share one style. Also rules blank sky and water, quiets the planks and darkens the greys.
   - **Zoomed redraw of the main group** (`deadwood2_spot.py` and `deadwood2_join.py`, about 20 s each, 4 versions; added with Deadwood). The focal figures are enlarged about 4x, redrawn alone and set back in at the same size, so faces and hands come out clear. Use it when a face is muddled.
7. **Re-ink** (`kit/reink.py` with `ink4.txt`, FLUX.2 klein, about 35 s each, 3 versions, 2048 x 768). Turns grey shading into real engraved lines. The prompt describes ONLY line style: naming objects makes the model add more of them.
8. **Finish** (`finish2.py`, seconds). Cleans small marks, deepens shade except on the foreground people (strength is `swell` in plan.json; 0.5 looked right for Galveston, so start there), writes the picture and the game file.
9. **Final check** (`artcheck.py` plus a look up close). Measured: focal point, negative space, game strip, detail on people, lead lines, darkness. By eye: number of figures, limbs, lettering, three alike, period.
10. **A person's review.** Nothing goes into the game before that.

## Tried and dropped
- Re-inking the code layout directly: exact composition and good faces, but buildings and ships stay stiff.
- Mixing parts from the direct re-inking and Z-Image: two styles, visible halos.
- Naming bales and people in the re-inking prompt: extra bales in the water, a second buyer.
- Deepening shade everywhere: faces go black.

- Shadow strength 0.5 on ground that is already densely hatched (Deadwood's slope): it clogs. `open` areas in plan.json thin the lines there instead. Aim for about 60% ink and under 20% solid black, as on the approved Galveston walls.

## Limits of the check
- Lead lines: measure each along its full visible length. A short stretch gives a false miss.
- It takes the figure count and focal point from the plan. A person must still count the figures.
- "Detail on the figures" and the 4% limits are our own yardsticks, not standard measures.

# Batch version (26 Dec 2026)

The same steps run from `kit/run.py`; see `kit/README.md`. What changed:
- Layouts come from seven scene types plus a settings file per town, instead of a new script per town.
- Front people are always redrawn enlarged, after the base has been picked.
- Darkness, dense ground and blank paper are set before the re-ink (`tone.py`), so one FLUX round of 2 pictures is enough.
- The finish thins dense ground only as far as the whole picture needs, and quiets the background until the people stand out.
- Looks by eye that stay: choose the base, choose the close-ups, check the finished picture.

Measured on two nameless test scenes (seconds, gulch / wharf): layout 12 / 6, five versions 218 / 198, five close-ups 106 / 101, base 6 / 6, re-ink 70 / 70, finish 11 / 7. About 6.5 to 7 minutes of machine time per town, without writing the settings file, the looks by eye, or redos.

Lessons from the tests:
- The re-ink wording must fit the ground. "Sunlit ground is open white paper" wiped the planks off the wharf (37% blank); Galveston's wording fixed it (12 to 15%).
- FLUX lightens wharves whatever the base: 16% dark in the test, from a base of 22 or 25%.
- Say in `text` exactly where each boat stands in the finished picture. The far steamer turned into a building when the wording put it elsewhere.
- Asking for sunlit faces hardly changed the close-ups. Choose light faces by eye.
- Lead lines are clipped to the picture before measuring. Lines running outside gave false misses.

# First five towns (26 Dec 2026): Dodge City, Fort Laramie, Santa Fe, Cheyenne, Prescott

One town for each of the depot, fort, plaza, street and logging types, so all seven types have now been run.

Machine time for all five: layouts 0.3 min, versions 8.7 min, close-ups 9 min, first finish 16.4 min. That is about 7 min a town. Corrections took longer than the first pass: several more finishing rounds of 2 to 11 min, plus about 25 s for each redrawn spot.

Lessons:
- Redraw wrong people and animals from the plain layout (`patch.py`, strength .50 to .60, wording that says exactly what they do). This beat every attempt to repair the full-size versions.
- Cut patches along an irregular outline and soften the edge. Square edges show as lines after inking.
- Leave no pale gap between a pasted figure and what stands behind it. The re-ink turns the gap into an object (Santa Fe's second pot).
- Look at the finished picture by eye even when all 8 checks pass. Dodge City passed at 19% dark with its hides and stores filled in solid; at 15% it fails the check and looks right.
- The finish now adds fine ground and sky strokes when more than 15% is bare paper, and deepens shaded sides in small steps when a picture is under 18% dark, leaving alone what is already dark.
- Models invent signs, poles and animals. Count people and look for lettering at every step.
- The skies and lower corners of these five look too much alike. None of their settings files gives a `seed`, so all five used the default, 7. Give every town its own.

# Second round (26 Dec 2026): Prescott and Cheyenne redone

- Prescott's perfect circle came from the layout drawing itself, not from the model. Fix such things in the layout, then redraw the spot from "layout".
- Cheyenne's "house on a train" was a boxcar next to an engine. Two standing cars with a gap between them read correctly.
- The re-ink can turn grass in the corners into marks that look like writing. Check the corners enlarged; `ink_clone` covers them.
- Two checks were accepted as they are: Cheyenne is 16% dark (target 18 to 25%; the approved Dodge City is 15%), and one roof line in Prescott misses the vanishing point by 5.6% (limit 4%). Prescott's other inking had a mottled wall and was 27% dark.

# Third round (26 Dec 2026): Denver, Fort Benton, Helena, Tucson, Sacramento
- Fort Benton lost its riverboat: the boats had become too alike.
- To take a big object out: join the empty area from another version, then redraw the far shore from a copy that is blurred inside but keeps its outline, at .60. That gives natural bluffs.
- Taking out a dark object lightens the whole picture. Firmer ruled water brought the darkness back into range.
- Passing the checks is not enough: the first inking of all five had faults the checks cannot see (a fourth person, a lost cap, a headless porter, cracks that looked like writing).
- Inking can shade in white things, such as a painted boat. Say so in `ink_text` and use another `ink_seed`; count the people again after every inking.
- Small animals need simple shapes. Fine lines on an ox 70 px long turn to mud when inked.
- Keep hats and caps clear of dark hulls and doorways.
- Never redraw plain ground, sky or a bare slope as a small patch: Z-Image invents objects there. Take that area from another version.
- When a patch gives a person a pale halo or debris, redraw the spot from "joined" at .42 to .52 so the surroundings are drawn with them.
- The lead-line check can lock on to grass at the foot of a wall (Denver, 11.6%). Compare with `check.png` before moving anything.

# Fourth round (26 Dec 2026): Laramie, Boise, Carson City, San Antonio, Salt Lake City
- New scene types range, orchard and lumberyard; street option `salt_lake`; plaza option `san_antonio`.
- Z-Image reads cloud-shaped tree crowns as giant leaves, and the word "apples" as huge fruit. Draw crowns in the source with thousands of short strokes, say "very tiny leaves", then redraw the whole picture from that source (box 0,0,1536,576 at .40).
- When people come out too big in the full redraw, redraw each one alone in a small box from "layout" and paste it in. They keep their natural size.
- Too light at phone size: add short slanted grass strokes to open ground, not ruled bands. Ruled bands read as ponds.
- The head check looks at the middle of the figure's box, so a person who bends forward can be flagged wrongly (Salt Lake City). Look before moving anything.
- Inking can drop a hat. Name the hat in `ink_text`.

# Fifth round (26 Dec 2026): El Paso, Fargo, Olympia, Redding, Virginia City (Montana)
- New scene types ford, harvest and tideflat; options depot `coach_stop` and street `virginia`.
- The re-ink bleaches rivers and wet flats, even from a source with dark water. Do not fight it in the source: `ink_water` in `picks.json` cuts level strokes into the water after inking (`kit/water.py`).
- The kit rules level lines into empty sky by height alone, so they can land on a bare hill between trees (Olympia). `ink_slope` clears that spot and puts loose grass strokes there.
- Build a base from the best parts of several versions first, then patch only what no version has. That took 25 patches for five towns.
- What the layout draws badly, the model draws badly: a rack load of round heaps came out as barrels. Lying sheaves in the layout gave sheaves in the picture.
- Z-Image keeps drawing a square broom as a shovel and a wheelbarrow wheel with a rubber tyre. Draw such small things by hand in the source (straw fan, wooden rim with eight spokes).
- Look for marks that read as writing on beams, packs and bare slopes; both inkings can have them.
- Accepted as they are: El Paso 15%, Olympia 17% and Redding 16% dark at phone size (target 18 to 25%), all clear at that size.
- Redding's coach wheels had to be redone, and the roundness check had flagged them: do not pass a flag of that check off as harmless. `kit/coachwheel.py` cuts wooden wheels straight into the inked picture (thin iron tyre, jointed rim, tapered spokes, banded hub, standing on the ground); the rest of the picture stays as it was, by `ink_parts` from `inked/wheels.png`. Use it for every coach and wagon seen from the side.

# Sixth round (26 Dec 2026): Albuquerque, Fort Worth, Kettle Falls, San Francisco, Silver City (Idaho)
- Five new scene types (`more5.py`).
- 42 patches in two rounds. Joining the best parts of several versions first (`w1`, `w2`, `w3`) still saves the most.
- Z-Image gives a horse beside longhorns a pair of horns, and puts a saguaro in Texas. Look at every animal's head and every plant.
- It keeps pure white panels white at any strength. Fill them with a neighbour's texture first, then redraw.
- Shed doors and shutters came out modern when enlarged on their own. Copy and mirror good sheds from the same picture instead.
- Sky lines ruled across bare hills came from the toning, which knew only the height of the horizon. Mark the hills with `"land"` in `picks.json`.
- A streaky deck: even out the light in the deck area with a wide, flat blur before inking; white streaks turn into black lines in the ink.
- Small hand repairs after inking go in a copy such as `inked/ropes.png`, brought in with `ink_parts` (chains on a willow basket became twisted rope).
- Check the size of props against the people beside them: a basket as wide as a man is tall had to be made 40% smaller (Kettle Falls). To change one prop in a finished picture, redraw it in the source, ink again, and join only that spot into the old inked picture along edges that are already there (poles, ledges).
- The lead-line check can fail on a line that a net rack or a person hides (San Francisco: foot of the sheds). Look at `check.png` before moving anything.

# Seventh round (26 Dec 2026, overnight): the last eighteen towns
- All eighteen were drawn in one night without a review in between, straight through to the sepia photo (`../antique-photo`). Two needed a fix afterwards.
- `ink_text` must describe what the drawing really shows. When it named a person, hat or beard that was not there, the inking added that person (Eureka got a third man, The Dalles a large man in a coat). Read it against `joined.png` before inking.
- Look at both inkings at full size every time. The one with more passed checks had the extra or enlarged person in Bismarck, Pueblo, The Dalles and Yankton.
- An `ink_parts` box round a person must cover that person in both inkings, hat to shadow. A box that began at the hat of one left the hat of the other floating above it.
- One long part of a machine against small animals and sheaves is too much for the model: Walla Walla worked once the horse sweep and the shocks were left out and the machine was bigger.
- Several waiting jobs could delete each other's graphics-card lock at a hand-over. `run.py` and `photo.py` now remove the lock only if it still belongs to the process that has gone.
