"""Runs texts through the font as a phone or a browser would (HarfBuzz) and looks for trouble: python3 check.py [font.ttf text.txt]
No empty boxes, no dotted circles, no bare al-lakuna or joiner left where a joined form belongs, and no two neighbours that touch."""
import os,sys,json,uharfbuzz as hb
from collections import Counter
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import affinity
HERE=os.path.dirname(os.path.abspath(__file__)); F=sys.argv[1] if len(sys.argv)>1 else HERE+'/../fonts/WaliPillaSans-Regular.ttf'; tt=TTFont(F); order=tt.getGlyphOrder(); gs=tt.getGlyphSet(); hf=hb.Font(hb.Face(hb.Blob.from_file_path(F))); memo={}
def geo(n):
    if n not in memo:
        p=DecomposingRecordingPen(gs); gs[n].draw(p); A=None; q=[]
        for v,a in p.value:
            if v=='moveTo': q=[a[0]]
            elif v=='lineTo': q.append(a[0])
            elif v=='qCurveTo':
                a=list(a)
                for i,c in enumerate(a[:-1]):
                    e=a[-1] if i==len(a)-2 else ((c[0]+a[i+1][0])/2,(c[1]+a[i+1][1])/2); s=q[-1]; q+=[tuple((1-t)**2*s[k]+2*t*(1-t)*c[k]+t*t*e[k] for k in(0,1)) for t in(.25,.5,.75,1)]
            elif v=='closePath' and len(q)>2: P=Polygon(q).buffer(0); A=P if A is None else A.symmetric_difference(P)
        memo[n]=A
    return memo[n]
def run(t,shapers=None):
    b=hb.Buffer(); b.add_str(t); b.guess_segment_properties(); hb.shape(hf,b,{}); x=0; out=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions): out.append((order[i.codepoint],x+p.x_offset,p.y_offset)); x+=p.x_advance
    return out
if __name__=='__main__':
    a=sys.argv[2] if len(sys.argv)>2 else HERE+'/test-text.txt'; W=json.load(open(a)) if a.endswith('json') else open(a).read(); W=sum(W,[]) if isinstance(W,list) and W and isinstance(W[0],list) else W; W=W.split() if isinstance(W,str) else W
    bad=Counter(); near=[]; used=set()
    for w in W:
        G=run(w); used|={g for g,_,_ in G}
        for g,_,_ in G:
            if g in('.notdef','dottedcircle','touch') or g.startswith(('m_','split')): bad[(g,w)]+=1
        if '\u200d' in w and any(g=='zwj' for g,_,_ in G): bad[('joiner left',w)]+=1
        S=[(g,affinity.translate(geo(g),x,y)) for g,x,y in G if geo(g) is not None]
        for (g,p),(h,q) in zip(S,S[1:]): near.append((p.distance(q),g,h,w))
    near.sort(key=lambda t:t[0]); seen={}
    for d,g,h,w in near: seen.setdefault((g,h),(d,w))
    print(len(W),'texts,',len(used),'shapes used; trouble:',dict(bad)); print('closest neighbours:'); [print(round(d),g,h,w) for (g,h),(d,w) in list(seen.items())[:20]]
