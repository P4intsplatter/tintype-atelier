"""inkcrop.py OUT TOWN x0 y0 x1 y1 [TOWN x0 y0 x1 y1 ...] : the same spot (1536-wide units) from both finished inks, side by side, big"""
import sys,os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from PIL import Image,ImageDraw
R=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'towns'); a=sys.argv[2:]; rows=[]
for i in range(0,len(a),5):
    t=a[i]; b=[float(v)*2048/1536 for v in a[i+1:i+5]]
    ims=[]
    for q in ('i43','i44'):
        p=rf'{R}\{t}\finished\{q}.png'
        if os.path.exists(p):
            m=Image.open(p).convert('L').crop([int(v) for v in b]); s=min(760/m.width,560/m.height); m=m.resize((int(m.width*s),int(m.height*s)),3); ImageDraw.Draw(m).text((4,4),f'{t} {q}',fill=0); ims.append(m)
    w=Image.new('L',(1536,max(m.height for m in ims)),255); [w.paste(m,(j*768,0)) for j,m in enumerate(ims)]; rows.append(w)
o=Image.new('L',(1536,sum(r.height+8 for r in rows)),200); y=0
for r in rows: o.paste(r,(0,y)); y+=r.height+8
o.save(rf'{R}\{sys.argv[1]}.png'); print(o.size)
