"""crop.py OUT x0 y0 x1 y1 TOWN [TOWN ...]: the same spot (in 2048 x 768 pixels) of toned photos, stacked, engraving left"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from PIL import Image
H=os.path.dirname(os.path.abspath(__file__)); E=os.path.join(os.path.dirname(H),'engraved-by-code','towns')
out,b,ts=sys.argv[1],[int(v) for v in sys.argv[2:6]],sys.argv[6:]; w=900; h=w*(b[3]-b[1])//(b[2]-b[0]); im=Image.new('RGB',(w*2+10,(h+8)*len(ts)),'white')
for i,t in enumerate(ts):
    for x,f in ((0,os.path.join(E,t,t+'.png')),(w+10,os.path.join(H,'toned',t+'.png'))): im.paste(Image.open(f).convert('RGB').crop(b).resize((w,h),Image.LANCZOS),(x,i*(h+8)))
im.save(os.path.join(H,'review',out+'.png'))
