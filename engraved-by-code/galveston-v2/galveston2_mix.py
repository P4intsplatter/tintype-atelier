"""Galveston through mix.py: same local Z-Image pass, wording trimmed from briefs/galveston.md (big shapes, people, materials only).
Usage: galveston_mix.py SOURCE.png OUTDIR softness:strength:seed ..."""
import os, runpy, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'mix.py'), encoding='utf-8-sig').read()
TEXT = (
    "The cotton wharf of Galveston, Texas, 1876, a wide flat empty plank wharf beside a calm bay, perfectly level horizon, flat island, no hills. "
    "At the left the side of a long plain wooden plank freight shed with an open black doorway, and behind it a row of tall flat-fronted brick stores with many narrow windows. "
    "Two railroad tracks lines run along the wharf with two old wooden boxcars. In front two Black dock workers in work shirts and braces "
    "move one big square-cornered box-shaped cotton bale on a two-wheeled hand truck, one in a straw hat pushing, one in a cap pulling. "
    "At the right a bearded cotton merchant in a long dark frock coat and pale wide hat stands with a cane beside a small stack of square-cornered box-shaped cotton bales "
    "wrapped in coarse cloth and tied with flat bands. Far away a mule pulls a two-wheeled cart of cotton bales, and a few tiny people walk. "
    "A two-masted wooden schooner is moored in the bay, one tall sail half set, its hull dark planks. Far beyond at the left an 1870s side-wheel paddle steamer with a big round paddle box "
    "amidships and one tall thin black funnel with smoke. A small schooner under sail far off. One round wooden mooring post. Plain walls and plain ships with no writing, no signs, no letters. ")
assert src.count('TEXT = (') == 1
a = src.index('TEXT = ('); b = src.index('STYLE = (')
exec(compile(src[:a] + 'TEXT = ' + repr(TEXT) + '\n' + src[b:].replace('weathered wood grain', 'weathered planks, coarse sackcloth, smooth water lines'), 'mix.py', 'exec'))
