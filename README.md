# Tintype Atelier

Makes aged 1870s "photographs" of frontier towns, on an ordinary gaming computer, with no paid service. Code decides *where everything stands*; two image models make it *look real*. It was built for the 45 town pictures in the game Dust to Dollars.

![Cheyenne in four steps: code layout, Z-Image, wood engraving, sepia photograph](docs/stages.jpg)

**These are not historical photographs.** Every picture is computer-made. The briefs draw on period sources, but the people are invented and the views are composed, not surveyed. Please say so if you use them.

## It works on real old prints too
![An engraving of 1525 by Lucas van Leyden, and the same scene as a computer-made sepia photograph](docs/old-print.jpg)

The left picture is a real engraving: Lucas van Leyden's *The Poet Virgil in a Basket*, from 1525. The right one was made from it here, piece by piece. One child was given a longer gown, and the seated woman's face, which the engraving hides, is invented. [How it is done](old-prints/README.md).

## Two stress tests
![An engraving of Isaac Newton under an apple tree and a tarot card of the Emperor, each beside the computer-made sepia photograph](docs/stress-tests.jpg)

Both photographs came from a single pass over the whole picture, with no pieces joined in.

- **Isaac Newton, a 19th-century engraving.** Joined from six pieces, he looked like an illustration; one pass gave even light, grain and glow. The price is in the details: the coat has lapels that the engraving does not.
- **The Emperor, a tarot card.** Bold outlines, flat colour, lettering, and a scan only 333 pixels wide. The pose, throne and face held up, and the numeral at the top vanished cleanly. But the shading strokes on the cloak became knitwear, a belt appeared from nowhere, and the hand on the staff lost a finger. A second round with more exact wording fixed most of that, but looked too clean, so the rougher first one stayed.

**Do not use this to restore photographs of real people.** The models redraw every pixel, so the faces would come back invented.

## Why not just prompt a model?
Prompts alone gave crowds, giant people, broken perspective and a different style each time. Here a small drawing kit places every building, wagon and person in metres in one 3D space, so scale and perspective are right before any model runs. The models only change the surface.

## What you need
- Windows and an NVIDIA card with 8 GB (made on an RTX 2060 Super with 32 GB of RAM). The scripts use a few Windows-only commands.
- Python 3.11 to 3.14 (the pinned packages have no ready-made Windows builds for 3.15), and about 14 GB of disk space for the models.

## Setting it up
Run these in this folder:
1. `pip install -r requirements.txt`
2. `python fetch.py` downloads the models and the image runner, and checks them.
3. Make a folder named `bin` and unpack both zips from `downloads` into it.

## A first picture
In `engraved-by-code/kit`:
1. Copy `examples/test-gulch.json` into the `towns` folder beside `kit`.
2. `python run.py layout test-gulch` draws the layout in seconds, without the graphics card.
3. `python run.py draw test-gulch`, then `close`, then `finish`, in the same way. This takes about 7 minutes in all. Stop after each one and look: choosing the best version by eye is most of the quality.
4. In `antique-photo`: `python photo.py render test-gulch --seed 500`, then `python photo.py tone test-gulch`. The photograph is in `toned`.

If you take every suggestion without looking, expect faults: our own test run came out with a modern street lamp. RECIPE.md lists the usual ones and their fixes.

[RECIPE.md](RECIPE.md) explains every step, including the photograph, with the exact settings and prompts. It also covers running the whole thing with a local LLM.

## What is in here
| Folder | What it holds |
|---|---|
| `engraved-by-code/kit` | the drawing kit, the batch runner and the art check |
| `engraved-by-code/briefs` | one page per town: year, viewpoint, landmarks, sources |
| `engraved-by-code/towns` | one settings file per town; in each town's folder its picks and finished engraving |
| `engraved-by-code/tools` | small helpers for comparing versions |
| `engraved-by-code/deadwood-v2`, `galveston-v2` | the first two towns, drawn by their own scripts |
| `antique-photo` | engraving to photograph: `toned` is full size (2048 x 768), `game` is 800 x 300 |
| `old-prints` | photographs from real old prints, with the 1525 example |

## Models used
[Z-Image Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo), [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) and [Qwen3 4B](https://huggingface.co/Qwen/Qwen3-4B) (all Apache 2.0), run by [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) (MIT). None of them is included here; `fetch.py` downloads them.

## License
Everything here is under the [MIT License](LICENSE): the code, settings, briefs and documents, and the finished pictures too, including the town pictures made for Dust to Dollars. Use them freely, and please say that they are computer-made. Pictures you make with the tool are not covered by this. The old pictures used as examples (the 1525 engraving, the Newton engraving and the 1909 Emperor drawing) are in the public domain.

## All forty-five
![All forty-five town pictures](docs/all-towns.jpg)