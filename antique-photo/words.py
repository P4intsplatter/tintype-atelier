"""words.py TOWN "sentence": sets a town's added sentence in extras.json"""
import json,sys,os
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'extras.json'); d=json.load(open(p,encoding='utf-8')); d[sys.argv[1]]=sys.argv[2]; json.dump(d,open(p,'w',encoding='utf-8'),indent=1,sort_keys=True); print(sys.argv[1],'->',sys.argv[2])
