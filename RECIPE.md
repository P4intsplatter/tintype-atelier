# Tintype Atelier: the whole recipe

**Makes:** an aged 1870s sepia photograph of a frontier town, 800 x 300 WebP under 60 KB.
**Idea:** code decides *where things are*, one image model makes them *look real*, a second makes them *one style*. No single model did all three well.

```
brief -> settings file -> LAYOUT (code) -> Z-IMAGE (believable shapes) -> pick and join -> FLUX (engraving) -> FLUX (photo) -> tone -> game
```

Time per town on an RTX 2060 Super (8 GB) with 32 GB RAM: about 7 minutes for the engraving, 40 seconds for the photo, plus looking and fixing.

## 1. Parts

| Part | Exact version |
|---|---|
| Image runner | stable-diffusion.cpp release `master-1307-0a45f1e`, Windows CUDA 12 build, plus its `cudart` zip (`sd-cli.exe`, `sd-server.exe`) |
| Z-Image Turbo | `leejet/Z-Image-Turbo-GGUF` : `z_image_turbo-Q6_K.gguf`; VAE `Comfy-Org/z_image_turbo` : `ae.safetensors` |
| FLUX.2 klein 4B | `leejet/FLUX.2-klein-4B-GGUF` : `flux-2-klein-4b-Q8_0.gguf`; VAE `Comfy-Org/flux2-klein-4B` : `flux2-vae.safetensors` |
| Text encoder for both | `unsloth/Qwen3-4B-GGUF` : `Qwen3-4B-Q6_K.gguf` (it only reads the prompts; it is not the LLM that runs this recipe) |
| Python for every step | 3.11 (up to 3.14 should work), 64-bit, with the numpy, scipy and Pillow named in `requirements.txt` |

`setup_python.py` puts that Python and its packages in `.venv`; the scripts go there by themselves, whichever `python` starts them. `fetch.py` downloads all the rest (about 13.5 GB) and checks it. The graphics card holds one job at a time: `kit/gpu.lock`.

## 2. Steps

Run from `engraved-by-code/kit` (1 to 6) and `antique-photo` (7 to 8).

**1. Brief** (`briefs/_TEMPLATE.md`). Year, viewpoint, 4 to 6 landmarks left to right with size and material, at most 3 people in front with one action each, what must not appear.

**2. Settings file** `towns/<id>.json`: `scene` type, `options`, its own `seed`, `mirror`, `foreground` (pose, place, words), `background`, and `text` describing the finished picture left to right. Three finished examples are in `towns/`, and `kit/examples` has more test scenes.

**3. Layout:** `run.py layout <id>`. Pure code, no AI, 5 to 12 s. Every object stands in metres in one 3D space seen by one camera, so sizes and perspective are right by construction. 1536 x 576: x = CX + 1200·X/Z, usually horizon at y 235, camera 3.4 m up, vanishing point at x 930. Front people stand 17 to 18 m away. **Fix the composition here;** what the layout draws badly, the models draw badly.

**4. Z-Image, five versions:** `run.py draw <id>`. Image-to-image from the layout (blurred 1.2 px), 12 steps, cfg 1, euler, strengths .42 .42 .46 .46 .50, seeds 11 to 15. Prompt = the town's `text`, the people's words, "Plain bare walls with no writing, no signs, no letters.", then:
> Black ink on white paper, an 1870s wood engraving from an illustrated newspaper, fine engraved lines, crisp hatching that follows the form, weathered wood grain, natural folds in the clothes, deep black shadows, open white paper in the sunlit ground and sky. Monochrome.

Without the runner, the direct call is:
```
sd-server --listen-port 8371 --diffusion-model z_image_turbo-Q6_K.gguf --vae ae.safetensors --llm Qwen3-4B-Q6_K.gguf --offload-to-cpu
POST http://127.0.0.1:8371/sdapi/v1/img2img
{"prompt": "...", "init_images": ["<base64 PNG>"], "denoising_strength": 0.42, "width": 1536, "height": 576, "steps": 12, "cfg_scale": 1.0, "sampler_name": "euler", "seed": 11, "batch_size": 1}
```
**LOOK** at `choose.png`. Count people. Put the best version in `picks.json` as `base`, and better areas of the others as `parts`.

**5. Close-ups:** `run.py close <id>`. The front people are cut out, enlarged, redrawn at .45 or .55 and set back at the same size. **LOOK** at `close.png`; pick `main` and `side`.

**6. Engrave:** `run.py finish <id>`. Evens the greys (about 22% dark, 24 for streets, 26 for wharves), then FLUX redraws it at 2048 x 768 in 4 steps, twice (seeds 43, 44), then cleans up and measures. The prompt is `ink.txt`, or `ink_<scene>.txt` for some scene types. It describes **line style only**: objects named in it get added again. **LOOK** at both inkings at full size; set `ink`.

**7. Photograph:** `photo.py render <id>`. The same FLUX model with the finished engraving as reference and this prompt (`wording.txt`):
> Turn this drawing into a real 1870s photograph, an antique sepia albumen print made from a wet-plate glass negative. Keep the same composition, the same viewpoint and every person, animal and building in the same place and at the same size, with skin tones and clothing as drawn. Real photographic surfaces: real skin, real cloth, real animal hair, weathered walls, dusty ground, soft natural daylight, continuous smooth grey-brown tones. Faces are small, soft and slightly blurred by the long exposure. Brown tones only, no other colour. Blank pale overexposed sky with faint uneven staining. Slightly soft focus toward the edges, gentle dark vignette, fine grain, a few specks and scratches. No drawn lines, no hatching, no ink outlines, no text.

Both FLUX steps are this one command:
```
sd-cli --diffusion-model flux-2-klein-4b-Q8_0.gguf --vae flux2-vae.safetensors --llm Qwen3-4B-Q6_K.gguf --offload-to-cpu --vae-tiling --cfg-scale 1.0 --sampling-method euler --steps 4 -W 2048 -H 768 -s SEED -b 1 -r INPUT.png -o OUT.png -p "PROMPT"
```
If the photo misreads something, add one or two sentences for that town with `words.py`, or try another seed.

**8. Tone and shrink:** `photo.py tone <id>`. Grey, then one shared brown for all towns: black (32,20,12), middle (150,121,92), white (236,220,192). Resize to 800 x 300, WebP, quality 88 stepping down until under 60 KB. **LOOK** at `toned/<id>.png` at full size.

**9. Into the game** (Dust to Dollars only; for your own project, just use the files in `game/`): copy `game/<id>.webp` to `art/towns/`, list the id in `TOWN_PICTURES` (`src/ui/fmt.js`), raise `VERSION` in `sw.js`, run `tests/town-pictures.test.js`.

## 3. Changing one spot of a finished picture
`spot.py try JOB.json`, look, then `spot.py place JOB.json SEED`. It redraws one box of the engraving, enlarged, and pastes it back through a soft-edged mask; every other pixel stays. Then render the photo again with **the same seed**, and the rest of the photo stays as it was.
- *Removing* something works from words alone.
- *Adding* something with working parts does not (a wagon came out with six wheels). Draw it with the kit, lay it on cleared ground, let FLUX finish it.

**Starting from a real old print instead of a layout:** see `old-prints/README.md`.

## 4. Rules for the picture
- At most 3 people in front, in true scale, faces kept soft. Main group on a thirds or golden point. 5 to 15% empty paper in the engraving.
- No signs or lettering. No railroad engines. No perfect circles. Nothing repeated so exactly that it looks stamped. No boat in full flat side view, and no two towns with the same boat.
- Parts of a machine or wagon must line up. When history and looks disagree, looks win.
- Towns named "Fort" get a Union soldier. Shaded walls still show their boards.

## 5. What goes wrong
| Problem | Answer |
|---|---|
| An extra person, a lost hat, a person grown larger | Count again after **every** model step. Use the other inking or another seed |
| The inking adds something you named | `ink_text` may only name what the drawing already shows |
| Rivers and wet flats turn white in the inking | `ink_water` in `picks.json` cuts the lines back in |
| People stand in the river in the photo | Say where the water is **and** where the dry ground is |
| Straw looks like plaster, cattle like horses | Name the thing in the photo wording |
| A small person's clothes go modern | Say less about them and try another seed |
| A bad person or animal | `patch.py`: redraw that box from the plain layout, strength .50 to .60 |
| Things invented on empty ground | Never redraw bare ground, sky or slope as a small patch; take it from another version |
| All checks pass but it looks wrong | Trust the eye. The checks cannot see an extra person |

## 6. Running it with a local LLM
- **It must be able to see pictures**, or a person does every LOOK. Those choices are most of the quality.
- Its jobs: write the brief and settings file, run the commands, fill in `picks.json`, write short fixes. It never draws.
- On an 8 GB card, unload it before each image step, or run it on the processor.
- Give it this file, `engraved-by-code/RULES.md`, `kit/README.md` and two or three `towns/*.json` with their `picks.json`. Work on one town at a time, one step per turn, and stop at every LOOK.
- `engraved-by-code/PIPELINE.md` holds the lessons from every round. `kit/approved.json` locks finished towns; never edit it to get past a warning.

## 7. If the tools are ever lost
The drawing kit (about 4,000 lines of Python in `kit/`, which includes the runner) is the one part this page cannot replace. Without it:
1. Start from any clean black line drawing with the right composition, 1536 x 576: a hand sketch, a traced photo, or a small script that places simple shapes in perspective.
2. Call Z-Image directly (step 4), and join the best areas in an image editor.
3. Call FLUX directly for the engraving (step 6), with this wording: "Redraw this exact picture as a finely cut 1870s wood engraving from an illustrated newspaper. Change only the drawing technique. Every shape stays exactly where it is and nothing is added. Pure black ink on white paper, no grey wash, no colour. Hand-cut lines that vary slightly in thickness. Medium-fine level ruled lines in the sky around open white clouds. Shaded ground and walls are built from separate hatching lines, never solid black. Nothing is written anywhere."
4. Call FLUX again for the photo (step 7), then tone it (step 8).