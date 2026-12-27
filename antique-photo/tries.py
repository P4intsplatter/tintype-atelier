"""tries.py OUT x0 y0 x1 y1 TOWN SEED [SEED ...]: the same spot from raw tries, stacked"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from PIL import Image, ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); b=[int(v) for v in sys.argv[2:6]]; t=sys.argv[6]; S=sys.argv[7:]; w=1200; h=w*(b[3]-b[1])//(b[2]-b[0]); im=Image.new('RGB',(w,(h+8)*len(S)),'white')
for i,s in enumerate(S): im.paste(Image.open(os.path.join(H,'raw',f'{t}_s{s}.png')).convert('RGB').crop(b).resize((w,h),Image.LANCZOS),(0,i*(h+8))); ImageDraw.Draw(im).text((6,i*(h+8)+4),s,fill='red')
im.save(os.path.join(H,'review',sys.argv[1]+'.png'))
