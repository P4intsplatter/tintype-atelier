# Photographs from real old prints

Turns a period engraving into an antique photograph. The worked example is Lucas van Leyden's *The Poet Virgil in a Basket* from 1525, in `examples/virgil-1525`; `photo.jpg` there is the result.

**Why in pieces:** one pass over the whole print gives smooth, plastic faces, and small things get lost or grow. Cut into enlarged pieces, the same engraving gives real skin, wool and beards, because every face gets more room. `prints.py` then fits each piece back onto the print and joins them at double size.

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

The top of `prints.py` explains every field.

## Learned from the example
- Count the people after every step. The whole-picture tries lost the child on the lap and turned a child round to face us.
- A small thing named in `scene` grows: the basket came out several times too big. Leave it out there, and give it a piece of its own.
- Go round people closely with `area`. The background of an enlarged piece is often invented, such as pale sky where the print has a wall.
- If a head comes out smaller than in the print, take it separately with `grow`.
- Old prints are casual about undressed children. Dress them in the drawing before the model sees it: copy `plate.png`, paint clothes over it, and name the copy as `drawing` for that piece. `retouched.png` in the example shows how rough that can be.
- Finely shaded engravings and etchings should suit this best. Plain woodcuts and crowds of tiny figures will be harder. Only this one print has been tried so far.

**Say that it is computer-made when you share one.** There are no photographs from 1525, but a good result can still fool people, and later centuries are easier to mistake.
