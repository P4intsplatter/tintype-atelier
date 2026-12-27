"""joins the picked parts of towns without the graphics card and shows them large: joinprev.py TOWN ... -> towns/_joined.png"""
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
K=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'kit'); sys.path.insert(0,K); os.chdir(K)
import run
from PIL import Image
R=os.path.join(os.path.dirname(K),'towns'); ts=sys.argv[1:]; S=Image.new('L',(1536,584*len(ts)),255)
for i,t in enumerate(ts):
    T=run.Town(R,t); keep=T.p('joined.png'); old=open(keep,'rb').read() if os.path.exists(keep) else None
    run.join(T); S.paste(Image.open(keep),(0,584*i))
    (open(keep,'wb').write(old) if old else os.remove(keep))
S.save(os.path.join(R,'_joined.png')); print(S.size)
