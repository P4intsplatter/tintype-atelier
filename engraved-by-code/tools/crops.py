"""crops the same box from several versions into one sheet: crops.py TOWN x0 y0 x1 y1 names..."""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from PIL import Image, ImageDraw
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'towns')
t=sys.argv[1]; b=tuple(map(int,sys.argv[2:6])); n=sys.argv[6:]
ims=[]
for v in n:
    for p in (f'{R}/{t}/versions/{v}.png',f'{R}/{t}/{v}.png',f'{R}/{t}/patches/{v}.png'):
        if os.path.exists(p): break
    im=Image.open(p).convert('L'); q=im.width/1536; c=im.crop(tuple(int(x*q) for x in b)); ims.append((v,c))
w=max(c.width for _,c in ims); f=min(3.,760/w); ims=[(v,c.resize((int(c.width*f),int(c.height*f)),Image.LANCZOS)) for v,c in ims]
cw=max(c.width for _,c in ims)+8; ch=max(c.height for _,c in ims)+20; cols=2 if len(ims)>1 else 1; rows=(len(ims)+cols-1)//cols
s=Image.new('L',(cw*cols,ch*rows),255); d=ImageDraw.Draw(s)
for i,(v,c) in enumerate(ims): x,y=(i%cols)*cw,(i//cols)*ch; s.paste(c,(x,y+18)); d.text((x+4,y+3),v,fill=0)
o=os.path.join(R,'_crops.png'); s.save(o); print(o,s.size)
