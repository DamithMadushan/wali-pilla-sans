"""Turns the strokes of letters.py into shapes, with one even pen that has soft ends, like a finger in sand."""
import math,numpy as np
from shapely.geometry import LineString,Point
from shapely.ops import unary_union
from shapely import affinity
PEN=13.5; SQUARE=.68; WIDE=1.10
def nodes(s): return [tuple(float(v) for v in p.split(',')) for p in s.split()]
def ctrl(a,b,k):
    """The four control points of a smooth curve between two points with given headings. k: 0.55 is a round quarter, more is squarer."""
    p0=np.array(a[:2]);p1=np.array(b[:2]); d0=np.array([math.cos(math.radians(a[2])),math.sin(math.radians(a[2]))]); d1=np.array([math.cos(math.radians(b[2])),math.sin(math.radians(b[2]))]); v=p1-p0; L=np.hypot(*v)
    c=d0[0]*d1[1]-d0[1]*d1[0]; h0=h1=L*.38
    if abs(c)>.2:
        s=(v[0]*d1[1]-v[1]*d1[0])/c; q=p0+d0*s; r=np.dot(p1-q,d1)      # where the two headings meet
        if s>0 and r>0 and s<3*L and r<3*L: h0=s*k; h1=r*k
    return p0,p0+d0*h0,p1-d1*h1,p1
def seg(a,b,k,n=48):
    c=ctrl(a,b,k); t=np.linspace(0,1,n)[:,None]
    return (1-t)**3*c[0]+3*(1-t)**2*t*c[1]+3*(1-t)*t*t*c[2]+t**3*c[3]
def path(s,k):
    q=nodes(s); out=[]
    for a,b in zip(q,q[1:]): c=seg(a,b,k); out.append(c if not out else c[1:])
    return np.vstack(out)
def strokes_of(strokes,k,wide,pen):
    """The strokes as (control points of each piece, pen width). A stroke that ends on another one is moved to its middle line, so that no round end sticks out."""
    S=[]
    for r in strokes.split('|'):
        w=pen
        if r.startswith('@'): a,r=r.split(' ',1); w=pen*float(a[1:])
        S.append(([(x*wide,y,h) for x,y,h in nodes(r)],w,[c for c in [ctrl(a,b,k) for a,b in zip(nodes(r),nodes(r)[1:])]]))
    def line(C,n=24):
        t=np.linspace(0,1,n)[:,None]; P=np.vstack([(1-t)**3*c[0]+3*(1-t)**2*t*c[1]+3*(1-t)*t*t*c[2]+t**3*c[3] for c in C]); P[:,0]*=wide; return P
    P=[line(C) for _,_,C in S]; out=[]; B=[LineString(p).buffer(w/2+.15) for p,(_,w,_) in zip(P,S)]
    for i,(q,w,C) in enumerate(S):
        nd=[[x/wide,y,h] for x,y,h in q]
        for e in(0,-1):
            d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[i],axis=0).T))]; far=P[i][d>w*1.6] if e==0 else P[i][d<d[-1]-w*1.6]      # its own other parts count too
            o=[(b,LineString(p),S[j][1]) for j,(b,p) in enumerate(zip(B,P)) if j!=i]+([(LineString(far).buffer(w/2+.15),LineString(far),w)] if len(far)>2 else [])
            c=Point(P[i][e]); D=c.buffer(w/2).difference(LineString(P[i]).buffer(w/2,cap_style='flat')); full=D.area; D=D.difference(unary_union([b for b,_,_ in o]))
            if not .8<D.area<.88*full: continue
            best=min(((l.distance(c),l) for _,l,v in o if v>=w*.8),default=(99,0),key=lambda t:t[0])
            if .2<best[0]<9.5: m=best[1].interpolate(best[1].project(c)); nd[e][0]=m.x/wide; nd[e][1]=m.y
        out.append(([ctrl(a,b,k) for a,b in zip(nd,nd[1:])],w))
    return out
def shape(strokes,pen=PEN,k=SQUARE,wide=WIDE,soft=0):
    q=[]; t=np.linspace(0,1,48)[:,None]
    for C,w in strokes_of(strokes,k,wide,pen):
        P=np.vstack([(1-t)**3*c[0]+3*(1-t)**2*t*c[1]+3*(1-t)*t*t*c[2]+t**3*c[3] for c in C]); P[:,0]*=wide; q.append(LineString(P).buffer(w/2,quad_segs=20))
    return unary_union(q)
def outline(strokes,scale,dx=0,fine=.25,pen=PEN,k=SQUARE,wide=WIDE):
    """The same shape as clean curves for a font file (needs the skia-pathops package): a path with y up, and what to multiply it by."""
    import pathops
    Z=fine*scale; all_=pathops.Path()
    for C,w in strokes_of(strokes,k,wide,pen):
        p=pathops.Path(); X=lambda c:(float((c[0]*wide+dx)*Z),float(c[1]*Z)); p.moveTo(*X(C[0][0]))
        for c in C:
            v=c[3]-c[0]; flat=max(abs(v[0]*(m-c[0])[1]-v[1]*(m-c[0])[0]) for m in c[1:3])/(np.hypot(*v)+1e-9)<.02
            p.lineTo(*X(c[3])) if flat else p.cubicTo(*X(c[1]),*X(c[2]),*X(c[3]))
        p.stroke(w*Z,pathops.LineCap.ROUND_CAP,pathops.LineJoin.ROUND_JOIN,4); p.convertConicsToQuads(.1); p.simplify(fix_winding=True,keep_starting_points=False); all_=pathops.op(all_,p,pathops.PathOp.UNION)
    all_.simplify(fix_winding=True,keep_starting_points=False,clockwise=True); return all_,1/fine
def polys(g): return [g] if g.geom_type=='Polygon' else [p for p in g.geoms if p.geom_type=='Polygon']
def draw(d,g,X,Y,z,fill,bg):
    """X, Y: where the ground line starts, in pixels; z: pixels for one unit."""
    for p in polys(g):
        d.polygon([(X+x*z,Y-y*z) for x,y in p.exterior.coords],fill=fill)
        for h in p.interiors: d.polygon([(X+x*z,Y-y*z) for x,y in h.coords],fill=bg)
