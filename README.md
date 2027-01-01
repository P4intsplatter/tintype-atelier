# Tintype Atelier

Makes aged "photographs" in the tintype style using basic hardware and no paid services. Available for local LLM use with a small Python 3-D drawing kit, FLUX.2 [klein], and Z-Image (downloaded, used locally). Given a brief, the LLM uses the kit to block the image in 3-D first; and then the two image models work together in layers to make it look *real*. This was originally built for the 45 town pictures in a game, but has proven to be more versatile than I thought.

![Cheyenne in four steps: code layout, Z-Image, wood engraving, sepia photograph](docs/stages.jpg)

## All forty-five
![All forty-five town pictures](docs/all-towns.jpg)

**These are not historical photographs!** Each was computer-made, some more obviously than others, but passable. The briefs drew on period sources for descriptions, landmarks and landscapes.

## The Fun part: old-prints

It works on real old art too!
![An engraving of 1525 by Lucas van Leyden, and the same scene as a computer-made sepia photograph](docs/old-print.jpg)

The left picture is Lucas van Leyden's *The Poet Virgil in a Basket*, an engraving from 1525. The right one was made from it using the pipeline. One child was given a longer gown, and the seated woman's face, which the engraving hides, is invented. Even the woman's foot inside the slipper was replicated. It kind of looks like a photo of a 1920's Shakespeare production. [How this works](old-prints/README.md).

## The other way round: a photograph as an engraving
The same folder also goes backwards, from a photograph to a black-and-white line engraving. The trick is a step in between: the image model first repaints the photograph as a smooth **clay sculpture**, and the engraving is made from that. Without it, the result looks like a traced photograph, with every curl and reflection. With it, hair becomes a few thick locks and cloth gets broad folds, closer to what an engraver would have drawn. The clay is a picture, not a 3D model. The best parts of several engravings can then be merged, and the lines and ink roughened as if printed by hand. [How this works](old-prints/README.md#the-other-way-round-a-photograph-as-an-engraving).

## Two fun stress tests I ran
![An engraving of Isaac Newton under an apple tree and a tarot card of the Emperor, each beside the computer-made sepia photograph](docs/stress-tests.jpg)

I wanted to see what it did with less material, so I gave it more stylized input images. Both photographs are generated from a single pass over the input.

- **Isaac Newton, a 19th-century engraving.** Lesson learned: the less detail in the original, the harder the generators work and the higher the risk of "AI-like"  tells
- **The Emperor, a tarot card.** A crappy input: Bold outlines, flat color, added lettering, and a scan only 333 pixels wide. The pose, throne and face held up. However, a belt appeared from nowhere and the hand on the staff did lose a finger. A second round with more exact wording fixed most of that, but looked too clean, I left this rougher version in the readme.

## What it can't do: 
**Do not try to use this to restore actual damaged photographs.** None of my attempts worked. The models tend to redraw every pixel, so damaged areas come back way too invented. All of my tests using it this way barely removed wrinkles, and usually blurred empty areas or generated completely new features.

## Why not just prompt a 2D-model?
Prompts alone gave crowds, giant people, broken perspective and a different style each time. Here a small drawing kit places every building, wagon and person within one 3D space, so scale and perspective are right before any 2-D model runs. 

## My specs for the tool
I'm running this on a pretty basic setup!
- An NVIDIA RTX 2060 Super did most of the work. That's 8 GB VRAM, and Windows had 32 GB of RAM available. The scripts use a few Windows-only commands.
- Python 3.11 to 3.14, 64-bit (the pinned packages have no ready-made Windows builds for 3.15), and about 14 GB of disk space for the models. A newer Python may stay installed beside it.

## Setting it up
Run these in this folder:
1. `python setup_python.py` finds a Python that fits and installs the right packages for this project alone, in `.venv`. Run it again if that Python is ever removed. After that `python` may be any version: the scripts move into `.venv` by themselves.
2. `python fetch.py` downloads the models and the image runner, and checks them.
3. Make a folder named `bin` and unpack both zips from `downloads` into it.

## A test picture for your LLM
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
| `engraved-by-code/briefs` | a template and five examples: year, viewpoint, landmarks, sources |
| `engraved-by-code/towns` | three finished examples (Cheyenne, Santa Fe, Yankton): settings file, picks and finished engraving |
| `engraved-by-code/tools` | small helpers for comparing versions |
| `engraved-by-code/deadwood-v2`, `galveston-v2` | the first two towns, drawn by their own scripts |
| `antique-photo` | engraving to photograph: `game` has all forty-five at 800 x 300, `toned` has the five examples at full size (2048 x 768) |
| `old-prints` | photographs from real old prints, with the 1525 example; and engravings from photographs, by way of clay |

## Models used
[Z-Image Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo), [FLUX.2 klein 4B](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B) and [Qwen3 4B](https://huggingface.co/Qwen/Qwen3-4B) (all Apache 2.0), run by [stable-diffusion.cpp](https://github.com/leejet/stable-diffusion.cpp) (MIT). None of them is included here; `fetch.py` downloads them.

## Builder's note:
Code was compiled by Claude via Claude Code, and carries some comment fingerprints. I'm lazy, and left them in in case they actually help someone.

## License
Everything here is under the [MIT License](LICENSE): the code, settings, briefs and documents, and the finished pictures too, including the town pictures made for Dust to Dollars. Use them freely, and please say that they are computer-made. Pictures you make with the tool are not covered by this. The old pictures used as examples (the 1525 engraving, the Newton engraving and the 1909 Emperor drawing) are in the public domain.
