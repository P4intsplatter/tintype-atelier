"""sets fields of picks.json: setpick.py TOWN key=json key=json ..."""
import json,os,sys
p=os.path.join(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'towns'),sys.argv[1],'picks.json'); d=json.load(open(p))
for a in sys.argv[2:]:
    k,v=a.split('=',1)
    try: d[k]=json.loads(v)
    except ValueError: d[k]=v
json.dump(d,open(p,'w')); print(sys.argv[1],{k:v for k,v in d.items() if k!='parts'})
