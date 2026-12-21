import re,json
from pathlib import Path
p=Path(__file__).resolve().parent
cams=json.loads((p/'cams5.json').read_text(encoding='utf8'))
view=p.parent/'Unity'/'Assets'/'CampusView.cs';s=view.read_text(encoding='utf8')
def vec(q):return 'P('+','.join(f'{x:.8f}f' for x in q)+')'
for case,number in ((31,23),(32,32)):
 c=cams[str(number)]
 line="            case %d: pos=%s;goal=pos+%s;up=%s;hf=%.6ff;break;"%(case,vec(c['pos']),vec(c['fwd']),vec(c['up']),c['hf'])
 s,n=re.subn('^ +case '+str(case)+': .*$',line,s,flags=re.M)
 assert n==1
 print(line)
view.write_text(s,encoding='utf8')
