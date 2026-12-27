"""Deadwood through mix.py: same local Z-Image pass, wording trimmed from briefs/deadwood.md.
Usage: deadwood2_mix.py SOURCE.png OUTDIR softness:strength:seed ..."""
import os, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'mix.py'), encoding='utf-8-sig').read()
TEXT = (
    "The gold camp of Deadwood, Dakota Territory, 1876, in a steep narrow gulch in the Black Hills. "
    "At the left a steep hillside in deep shadow, cut over, with tree stumps, bare dead tree trunks and a few dark pines. "
    "At its foot a bearded miner in a pale hat, work shirt and braces shovels gravel into a long open wooden plank sluice box on low trestle legs. "
    "Beside the sluice a second miner in a pale hat and dark waistcoat kneels at the edge of the creek and dips a round gold pan in the water. "
    "A shallow stony creek runs straight from the far town to the front. "
    "At the right of the creek a bearded prospector in a broad dark hat walks alone to the left on the empty dirt street with a pickaxe on his shoulder. "
    "Across the creek under the slope a white canvas tent, a log cabin and small plank shacks. "
    "At the right a straight row of rough wooden buildings along the dirt street, each one different: a plain false-front plank building with a shingled porch on posts, "
    "a low log cabin, a tall two-storey false-front plank building, a small gabled store. "
    "Far away up the street a man leads a pack mule, and two tiny people walk. Low hills with pines close the end of the gulch, thin chimney smoke. "
    "Plain bare plank walls with no writing, no signs, no letters. ")
assert src.count('TEXT = (') == 1
a = src.index('TEXT = ('); b = src.index('STYLE = (')
exec(compile(src[:a] + 'TEXT = ' + repr(TEXT) + '\n' + src[b:], 'mix.py', 'exec'))
