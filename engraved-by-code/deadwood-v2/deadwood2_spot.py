"""Spot redraw of the two miners at the sluice: the 400 x 150 patch at (400, 325) enlarged to 1536 x 576 and passed through mix.py.
Usage: deadwood2_spot.py BASE.png OUTDIR softness:strength:seed ..."""
import os, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'mix.py'), encoding='utf-8-sig').read(); os.makedirs(sys.argv[2], exist_ok=True)
crop = os.path.join(sys.argv[2], 'crop.png'); Image.open(sys.argv[1]).convert('L').crop((400, 325, 800, 475)).resize((1536, 576), Image.LANCZOS).save(crop); sys.argv[1] = crop
TEXT = ("Two gold miners at work beside a creek, Black Hills, 1876. At the left a bearded miner in a pale slouch hat, work shirt and braces stands and shovels gravel "
        "into a long open wooden plank sluice box on low trestle legs. At the right a second bearded miner in a pale wide-brimmed slouch hat and dark waistcoat with rolled white sleeves kneels on one knee, "
        "his face clearly seen in profile looking down, and holds a round shallow metal gold pan with both hands. Stony ground, a white tent edge behind. ")
a = src.index('TEXT = ('); b = src.index('STYLE = (')
exec(compile(src[:a] + 'TEXT = ' + repr(TEXT) + '\n' + src[b:], 'mix.py', 'exec'))
