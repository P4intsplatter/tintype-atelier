# Photographs from real old prints

Turns a period engraving into an antique photograph. The worked example is Lucas van Leyden's *The Poet Virgil in a Basket* from 1525, in `examples/virgil-1525`; `photo.jpg` there is the result.

**Why in pieces:** one pass over the whole print gives smooth, plastic faces, and small things get lost or grow. Cut into enlarged pieces, the same engraving gives real skin, wool and beards, because every face gets more room. `prints.py` then fits each piece back onto the print and joins them at double size.

**When not to use pieces:** if the print shows one large figure, keep the best whole picture and leave `pieces` and `join` empty. The figure already gets enough room, and pieces laid over it make the photograph look drawn.

## Try the example
In this folder, after setting up the models (see the main README):
```
python prints.py whole examples/virgil-1525 --used
python prints.py pieces examples/virgil-1525 --used
python prints.py join examples/virgil-1525
```
About 5 minutes on an 8 GB card. `before_and_after.png` in that folder shows the print beside the photograph.

## Your own print
1. `python prints.py new jobs/my-print scan.jpg`. In `jobs/my-print/job.json`, set `crop` so that only the print is left, without the paper margin. Then `python prints.py grid jobs/my-print` draws `grid.png`, the print with coordinates.
2. Write `scene`: the place, the year, and the people by what they wear and do. Run `python prints.py whole jobs/my-print` and look at the tries.
3. Choose 3 to 6 pieces on `grid.png`, each round one group of people or one building, and give each its own `text`. Run `python prints.py pieces jobs/my-print`, then `python prints.py look jobs/my-print`, and choose by eye in `look.png`.
4. Put the best whole picture in `base` and the best tries in `join`. Each `area` is an outline of what to take from that try, in the coordinates of `grid.png`. Run `python prints.py join jobs/my-print`, look closely at the edges, and adjust.
5. If you want it to look like a badly kept plate, run `python prints.py age jobs/my-print` (see below).

The top of `prints.py` explains every field.

## Objects without people
The usual wording asks for human faces and a pale sky. For a still life, such as a book on a table, add this line to `job.json`:
```
"subject": "still-life"
```
Name the objects and their materials in `scene`, and what they lie on: the wording itself names no object, because anything named in it may be added to the picture. Without this line nothing changes.

One object needs no pieces: choose the best whole picture, put it in `base`, leave `pieces` and `join` empty, and run `join` to give it its brown tone.

## Joining without edges
New jobs have `"low": 50` in `job.json`: each patch takes its broad light from the picture under it, so no edge or ring shows. If a patch still looks too light or too dark, give that entry of `join` a smaller `low` of its own, about 30 for a face. If the rim of a dark thing fades into the sky, the patch does not cover the same shape in the picture under it: give that entry `"low": 0`. Entries with `grow` do this by themselves. Jobs without `low`, such as the example, are joined the older way, with one change of light for the whole try.

New jobs also have `"fit": "pieces"`: the pictures are moved and stretched to match the drawing only when `join` has entries. A whole picture on its own is used exactly as it came, so it may sit a few pixels away from the drawing. Jobs without this line are always fitted, which can skew a single picture or leave a thin dark strip at its edge; add the line to an older one-pass job to avoid that. With pieces, look at the number of spots that `join` prints: an hourglass fitted on only 4 came out leaning.

## Aging
`python prints.py age jobs/my-print` turns the joined photograph into `aged.png`, with water stains, scratches, splashes, fog, grain and a flaking edge. It takes less than a minute, needs no graphics card, and works without any settings. To steer it, fill in `age` in `job.json`, with places as on `grid.png`:
```
"age": {"faces": [[728, 114], [300, 225, 50]], "hands": [[640, 200]], "stains": 2, "scratches": [[530, 40, 86, 720, 0.9, 3]]}
```
- Name the `faces`. The damage thins out there and the eyes keep their contrast. `aged_faces.png` shows each face before and after; look at it every time, because aging can wash out a gaze.
- `stains` and `scratches` are either a number or a list of places. `"stains": 0` leaves them out.
- Every stain and scratch has its own chance, so adding one at the end of a list leaves the rest of the picture as it was. For other damage everywhere, change `seed`.

## The other way round: a photograph as an engraving
`engrave.py` turns a photograph, made with this tool or any other, into a finely cut line engraving, pure black on white.

### The short way
Nothing has to be described:
1. `python engrave.py new jobs/my-engraving photo.png`
2. `python engrave.py draw jobs/my-engraving` makes two tries. Choose by eye in `engraved_look.png`.
3. `python engrave.py wear jobs/my-engraving 1` makes try 1 look cut and printed by hand: `worn_s1.png`.

### The default prompt
Without a type, this is everything the model is told. It is in `wording_engraving_any.txt`:

> Redraw this picture as a finely cut 19th-century wood engraving: pure black ink on white paper, no grey. Change only the technique. Every shape, face, expression and gaze stays exactly as it is, and every part stays as light or as dark as in the picture. `{note}` All shading is thin, slightly uneven hand-cut lines that follow the surface, with white paper between them, even in the darks. No signature.

What each part is for:
- **Redraw, pure black ink, no grey:** the style, and no grey wash between the lines.
- **Change only the technique, every shape stays:** nothing moves, appears or disappears. Faces, expression and gaze are named because they go wrong first.
- **As light or as dark as in the picture:** the model takes light and dark from the photograph, so nobody has to list them.
- **`{note}`:** empty at first. If something comes out wrong, say only that in `"note"` in `engrave.json`, in a sentence or two, and run `draw` again with `--redo`. "The walls of the room are light grey, covered with fine level lines." gave blank walls a light tint and left the rest much the same.
- **Thin, slightly uneven hand-cut lines:** so that it does not look drawn by a machine. Large black areas can still come out solid.

It is short on purpose. On the two photographs it was tried on, a street and a room, these 69 words kept light and dark at least as well as 460 to 490 words that described every thing in the picture, and smiles better. So before adding words to the file, try a note. A try takes about a minute and a half, because there is one drawing instead of two.

`faces`, `marks` and `merge` (see below) work here too. Leave out the clay step: clay has no light and dark, and without a description the model has to guess them.

### Types
Start without a type. Name one, as the last word of `new`, if you want what it adds and are ready to describe the picture by hand. In `engrave.json` the type is called `kind`.

| Type | For | What it adds | To fill in |
|---|---|---|---|
| none (`any`) | everything; the place to start | nothing | nothing; `note` if needed |
| `portrait` | one person with bare skin to be seen | an even ruled background, and a second drawing with fewer lines for the skin | `subject`, `background`, `person`, `skin` |
| `still-life` | objects without people | an even ruled background | `subject`, `background` |
| `scene` | several people among buildings, out of doors | ruled walls, and the second drawing for the skin | `subject`, `buildings`; `ground`, `walls` and `skin` if they matter |

- The default has not been tried on single portraits or objects yet. It does not ask for the even background, so use `portrait` or `still-life` if you want that.
- `scene` speaks of stones and bricks. For a room use no type: in the test, `scene` with the clay step drew a stone wall in an office.

A `portrait` takes these fields. `still-life` takes the same without `person` and `skin`; the fields of a `scene` are further down:
```json
"subject": "The coat is dark, closely hatched, with the folds in white lines. The collar stays bare paper.",
"background": ["The whole wall behind", "from the left edge of the picture to the right edge, and from the top edge down to the table"],
"ground": "The table is dark, with level lines.",
"person": ["The man", "His"],
"skin": "fair, light skin"
```

### Working with a type
**With a type, use the clay step for portraits and single objects.** Engraved directly, a photograph keeps every curl, crease and reflection, and the result looks like a traced photograph. So the image model first repaints it as a smooth, untextured clay sculpture, and the engraving is made from that. Hair becomes a few thick locks, cloth gets broad folds, and metal loses its reflections, closer to what an engraver would have drawn. It is called clay because it looks like clay: it is a picture made by the image model, not a 3D model. For a busy `scene`, engrave the photograph as well and compare: in the test the clay gave calmer walls and cloth, but lost small things. A child's face half hidden behind a cloth disappeared, a dark beard became a pale lock of hair, and a carved date was gone.

1. `python engrave.py new jobs/my-engraving jobs/my-print/photo.png portrait`, or `still-life` or `scene`.
2. Fill in `jobs/my-engraving/engrave.json`. In `subject`, say how each thing is shaded: light or dark, which way its lines run, what stays bare paper. In `background`, say which part gets even ruled lines, and from where to where; a scene has `buildings` instead.
3. `python engrave.py clay jobs/my-engraving` makes the clay picture. Look at `clay_look.png`: the same things should be in the same places.
4. `python engrave.py draw jobs/my-engraving --clay` engraves the clay. Choose by eye in `engraved_clay_look.png`.
5. `python engrave.py draw jobs/my-engraving` engraves the photograph itself, for comparison and as a source of parts: see `engraved_look.png`.
6. If some things are better in one and some in the other, `python engrave.py merge jobs/my-engraving` puts them together (see below).
7. `python engrave.py wear jobs/my-engraving merged` makes it look cut and printed by hand: `worn_merged.png`, at double size. Instead of `merged` you can name a try, such as `clay_s1` or `2`. It takes about half a minute each and needs no graphics card.

On an 8 GB card a still life takes about a minute and a half per try, a portrait twice that and once more for its mask. Each picture of clay, and each outline that `merge` has to find, takes about 40 seconds. The top of `engrave.py` explains every field.

A `scene` takes these fields:
```json
"subject": "The cloaks of the standing men are dark, closely hatched along the folds.",
"buildings": "The stone wall behind the men is middle grey. The brick house is light grey.",
"ground": "The sky is open white paper.",
"walls": ["every stone wall and brick wall of the buildings", 1],
"skin": "light skin"
```
- **`walls`:** the model leaves pale walls as blank paper, whatever the wording says and however dark the photograph is made. So it only marks where the walls are, and `walls.py` rules fine level lines there, following the light and dark of the photograph. The number is the strength, from 0 to 2. Leave `walls` out for none.
- **`skin`:** small faces count too, and children. Look at `flesh_mask.png` every time: in the test it also took in parts of two caps and a sleeve. Paint such places black, delete the `engraved_s...` pictures and run `draw` again; that needs no graphics card.
- Only walls get their tone back. Grey cloth can still come out too pale, such as caps and a gown in the test.
- Small faces can still go wrong, such as a child's eyes. Compare the tries, then redraw the bad ones with `faces` (see below). Tried on one street scene of about twenty people.

### Small faces
In a whole scene a small face gets only some fifty pixels, too few for eyes and a mouth made of lines. `faces` cuts each one out of the photograph, engraves it several times larger, and sets only the head back:
1. `python engrave.py faces jobs/my-engraving` draws `faces_grid.png`, the photograph with coordinates.
2. List the bad faces in `engrave.json`. `at` is the middle of the head and its height, hair or hat included:
```json
"faces": [
  {"name": "child", "at": [213, 711, 68], "who": "a young child with curly hair", "looks": "The child looks up to the right."}
]
```
3. `python engrave.py faces jobs/my-engraving merged`, or a try such as `s1`, gives `engraved_merged_faces.png`. Look at `faces_look.png`: the photograph, the new drawings, the engraving before and after. `"use": 2` takes the second drawing.
4. `python engrave.py wear jobs/my-engraving merged_faces`.

- It takes about a minute for a small face and up to two for a large one. The drawings are kept, so choosing another or using them in another try is quicker.
- A head is only set in if its outline matches the old one by at least 70%; otherwise the engraving stays as it was there. Look at the two `..._head...` pictures it names and paint the wrong one right (white is the head).
- After changing `at`, `who`, `looks` or `part`, or after a new engraving, add `--redo`. It makes every listed face again and also replaces outlines painted by hand, so keep copies of those.
- Two heads that touch have no outline between them. List them as one face, and name everything that belongs to both in `part`. In the test that still needed some painting by hand.
- The smaller the face, the more of it is invented: a man's head 46 pixels high got features that the photograph only hints at.

### Lettering
Small marks, such as a date cut into a stone, nearly vanish in a whole scene. When the model draws them again, they easily turn into a typeface. So `marks` draws and reads nothing: it lifts the dark strokes from the photograph as they are, with their uneven width and gaps.
1. List them in `engrave.json`. `in` is a box round the marks with a little room, as left, top, right, bottom in pixels of the photograph:
```json
"marks": [
  {"name": "stone", "in": [77, 953, 138, 1002], "strength": 0.75}
]
```
2. `python engrave.py marks jobs/my-engraving merged_faces`, or a try such as `s1`, gives `engraved_merged_faces_marks.png`. Look at `marks_look.png`: the photograph, the strokes that were found in red, the engraving before and after.
3. `python engrave.py wear jobs/my-engraving merged_faces_marks`.

- `strength` is how much of their ink the strokes keep, from 0.2 to 1. Shallow places go first. At 0.75 the date in the test was light and easy to read; at 0.55 it began to fall apart.
- It needs dark marks on a fairly plain, paler surface, and has only been tried on one such stone. A stain or crack inside the box counts as a stroke, so look at the red picture and make the box smaller if needed. Whatever reaches out of the box is left out, so a letter must not touch its edge.
- Run it after `faces`. It needs no graphics card.

New jobs with a type already have `clay` settings that suit it. Older jobs do without, or can get them by hand. `merge` needs to know what comes from where:
```json
"clay": {"shapes": "The hair is a few large, thick, smooth locks.", "shading": "His hair and coat are dark."},
"merge": {"base": "s1", "parts": [
  {"name": "man", "from": "clay_s1", "what": "the whole seated man: his hair, face, hands, clothes and shoes", "without": "the hat beside him on the bench"}
]}
```

- **Skin:** lines that suit cloth and stone make a face look old. A portrait is therefore drawn twice, and the skin is taken from the drawing with fewer lines. The model finds the skin by itself; look at `flesh_mask.png`, and paint it right if it missed something. Say in `skin` what the skin is like in the photograph. Only one man with fair skin has been tried.
- **Background:** without the sentence about ruled lines, bright parts of the backdrop come out as blank paper.
- **Wear:** the lines wander, swell and break, the ink is a little uneven, and the paper is slightly warm. There are no stains or tears, because published engravings are usually cleaned up and only their lines stay rough. Each part has its own strength, 1 if not given: `"wear": {"lines": 1.5, "ink": 1, "paper": 0}` in `engrave.json` gives rougher lines on plain white.
- **Clay:** it has no light and dark materials, so say in `subject`, or in `"clay": {"shading": "..."}`, what is dark and what is light. Otherwise it is a guess: in one test dark hair came out pale and a stone ball black. In the tests the tree still came out pale, and a house appeared that was not there.
- **Best of both:** `merge` takes things from one engraving and puts them into another, such as the man from the clay into the scene from the photograph. It cuts along the outline, which the model finds, and draws the thin strip round it again in the style of the background. Look at the `..._mask_...` pictures; white is what gets cut out, and you can paint them right by hand. Things that touch tend to be cut out together, as his hat was: name them in `without`, and they stay as they are in the base. Tried on one man and one samovar; grass and leaves will be harder. Put `wear` last, so that the ink and the lines match everywhere: `python engrave.py wear jobs/my-engraving merged`.
- Make at least two tries. Small things can go wrong in one and not in the next, such as a third end on a tied rope.
- Spots and scratches in the photograph are copied as ink, so start from `photo.png`, not `aged.png`.
- It draws what the photograph shows, not the print the photograph came from. Details lost on the way there stay lost.
- Name only what is in the picture, as with photographs: anything else you name may be added.

## Learned from the example
- Count the people after every step. The whole-picture tries lost the child on the lap and turned a child round to face us.
- A small thing named in `scene` grows: the basket came out several times too big. Leave it out there, and give it a piece of its own.
- Go round people closely with `area`. The background of an enlarged piece is often invented, such as pale sky where the print has a wall.
- If a head comes out smaller than in the print, take it separately with `grow`.
- Old prints are casual about undressed children. Dress them in the drawing before the model sees it: copy `plate.png`, paint clothes over it, and name the copy as `drawing` for that piece. `retouched.png` in the example shows how rough that can be.
- Finely shaded engravings and etchings should suit this best. Plain woodcuts and crowds of tiny figures will be harder.

## Learned from a print with one large figure
A 19th-century engraving of a single seated man, tried both ways:
- Joined from pieces, he looked like an illustration. Each piece brings its own light, and an enlarged piece is sharper than the picture round it (his was made at 2.4 times the scale of the base). One pass gave even light, grain and glow.
- Put clothing details in `scene` instead of in pieces, and try several seeds. Most details came through (braid, buckled shoes), but not all: the coat kept its lapels.
- A grey ring round a piece that lies against the sky comes from matching its tones to the base. `low` (see above) avoids it; in a job without `low`, `"match": 0` on that entry of `join` takes most of it away.

## Learned from bold, flat artwork
A tarot card with thick outlines and flat colour, in one pass:
- Sparse shading strokes are taken for texture: on cloth they become knitting, on stone they become holes. Naming the material in `scene` helps ("smooth woven cloth"), but too many words like that make the picture look scrubbed.
- Count the fingers on every try, at full size. Naming all four fingers did not settle it; more seeds did.
- Name every small thing that matters, and leave out what is not there. A cross and an emblem that `scene` did not mention were lost. "No belt" can bring a belt.
- Lettering inside the picture usually vanishes, but look for ghosts of it in the sky.

## Learned from still lifes
Four line drawings with `"subject": "still-life"`, each in one pass: an open book, a brass samovar, an hourglass and a black teapot.
- Brass, clear glass, glazed pottery, paper and leather all came out believable, and nobody and no sky was added.
- Bold black drawings work. The teapot is almost solid black, and its white flower pattern came through nearly line for line.
- Details drawn only as thin lines are the first to go: the samovar's flat panels became smooth and round although `scene` named them. Compare the tries; one of two kept the notched collar that the other lost.
- An object that fills the drawing may come out smaller in the picture, as the hourglass did in both tries.
- A pale object on a pale table loses its outline once it is toned. Name a darker table in `scene`; this is untested.

**Not for photographs of real people.** The model redraws every face, so a damaged old photograph would come back with strangers in it.

**Say that it is computer-made when you share one.** There are no photographs from 1525, but a good result can still fool people, and later centuries are easier to mistake. An aged one fools people more easily still.
