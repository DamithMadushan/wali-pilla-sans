"""Makes the font file from the drawings: python3 build.py [out.ttf]"""
import sys,os,json,math,numpy as np
from multiprocessing import Pool
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.ttLib import newTable
from shapely.geometry import Polygon
import letters as L,latin,pen
EM=2000; U=13.; ASC,DESC=2180,680; VERSION="0.3"
# ---- which glyphs: name -> (strokes, wide, kind)
MARK={'al':0xdca,'i':0xdd2,'ii':0xdd3,'u':0xdd4,'uu':0xdd6}
SI,MK,LA={}, {}, {}          # letters, zero-width fallback marks, Latin
cmap={}
for cp,s in L.vowels().items(): SI['v%04X'%cp]=s; cmap[cp]='v%04X'%cp
for n,cp in L.CP.items(): cmap[cp]=n
COMB=['al','i','ii','u','uu','r','r+al','r+i','r+ii','r+u','r+uu','rep','rep+al','rep+i','rep+ii','rep+u','rep+uu']
for n in L.BASE:
    SI[n]=L.make(n)
    for c in COMB:
        if n in('ra','lla') and c.startswith('r+u'): continue
        if n=='ra' and c in('r','r+al','r+i','r+ii'): continue
        SI[n+'.'+c.replace('+','_')]=L.make(n,c)
SI['ra.ae']=L.make('ra','ae'); SI['ra.aee']=L.make('ra','aee')
S=L.SIGN; sh=L.sh
SI.update(aa=S['aa'],aa_al=S['aa']+"|"+L.flag(22,84,136),ae=S['ae'],aee=S['aee'],e=S['e'],ai=S['e']+"|"+sh(S['e'],108),ru=S['ru_'],ruu=S['ru_']+"|"+sh(S['ru_'],66),au=S['au'],auu=S['au']+"|"+sh(S['au'],84),am=S['am'],ah=S['ah'],yan=S['yan'],kund=L.KUND)
for k,v in L.YAN.items(): SI['yan.'+k]=S['yan']+"|"+v
cmap.update({0xdcf:'aa',0xdd0:'ae',0xdd1:'aee',0xdd9:'e',0xddb:'ai',0xdd8:'ru',0xdf2:'ruu',0xddf:'au',0xdf3:'auu',0xd82:'am',0xd83:'ah',0xdf4:'kund'})
MK=dict(al=L.flag(-46,84),i=L.hood(-84,-18,90),ii=L.hoodii(-84,-18,90),u=L.foot(-16,-88),uu=L.footuu(-16,-88),r=L.rak(-88,-14),rep=L.rep(-50))
for n,cp in MARK.items(): cmap[cp]=n
for c,s in latin.A.items(): LA['u%04X'%ord(c)]=s; cmap[ord(c)]='u%04X'%ord(c)
cmap.update({0xad:'u002D',0x2010:'u002D',0x2011:'u002D',0x2212:'u2013'})
SPLIT={0xdda:'split_ee',0xddc:'split_o',0xddd:'split_oo',0xdde:'split_au'}      # what stands there if a program does not split the sign
SI.update(split_ee=S['e']+"|"+L.flag(60,86,140),split_o=S['e']+"|"+sh(S['aa'],108),split_oo=S['e']+"|"+sh(SI['aa_al'],108),split_au=S['e']+"|"+sh(S['au'],108)); cmap.update(SPLIT)
DC="|".join(latin.dot(42+34*math.cos(a),42+34*math.sin(a),.62) for a in np.arange(12)*math.pi/6)
# ---- shape -> outline
def rings(s,dx,wide,fine):
    """The clean curves of a shape: for each ring the start and (control point or None, end) steps, in font units."""
    p,z=pen.outline(s,U,dx,fine,wide=wide); out=[]; V=lambda q:np.array(q)*z; flat=[]
    for verb,pts in p.segments:
        if verb=='moveTo': st=cur=V(pts[0]); r=[]; pl=[cur]
        elif verb=='lineTo': cur=V(pts[0]); r.append((None,cur)); pl.append(cur)
        elif verb=='qCurveTo':
            for i,x in enumerate(pts[:-1]):
                x=V(x); e=(x+V(pts[i+1]))/2 if i+2<len(pts) else V(pts[-1]); pl+=[.25*pl[-1]+.5*x+.25*e+0*x,e]; r.append((x,e))
        elif verb in('closePath','endPath'):
            if len(pl)>2 and Polygon(pl).area>14*U*U: out.append((st,r))
    return out
def check(out,g,dx):
    """How far the curves are from the plain drawing of the same strokes, in square units (skia can lose a piece)."""
    from shapely.ops import unary_union
    from shapely import affinity
    A=None
    for st,r in out:
        q=[st]; 
        for c,e in r: a=q[-1]; q+= [e] if c is None else [(1-t)**2*a+2*t*(1-t)*c+t*t*e for t in np.linspace(.125,1,8)]
        P=Polygon(np.array(q)/U).buffer(0); A=P if A is None else A.symmetric_difference(P)
    return affinity.translate(A,-dx).symmetric_difference(g).buffer(-.5).area
def side(g,left,lo,hi):
    """How open a side is: the mean gap between the outermost point and the edge, in a band of heights."""
    from shapely.geometry import LineString
    x0,_,x1,_=g.bounds; e=x0 if left else x1; q=[]
    for y in np.linspace(lo,hi,12):
        c=g.intersection(LineString([(x0-1,y),(x1+1,y)])); q.append(26 if c.is_empty else min(26,abs((c.bounds[0] if left else c.bounds[2])-e)))
    return sum(q)/len(q)
def work(a):
    n,s,wide,kind,ref=a; g=pen.shape(s,wide=wide)
    if kind=='mark': dx=0;w=0
    elif kind=='dc': b=g.bounds; dx=8-b[0]; w=b[2]-b[0]+16
    else:
        r=pen.shape(ref,wide=wide) if ref else g            # the letter alone sets the space, its signs do not
        lo,hi=(4,80) if kind=='si' else (4,92) if n[1:]<'u0061' and n>='u0030' else (4,66); x0,_,x1,_=r.bounds
        if kind=='punct': l=q=9.
        else: l=max(2.,9.5-.55*side(r,1,lo,hi)); q=max(2.,9.5-.55*side(r,0,lo,hi))
        if kind=='la': l+=1.3; q+=1.3
        if n.split('.')[0] in('aa','aa_al','ae','aee','au','auu','ru','ruu','am','ah'): l=min(l,4.5)
        if n.startswith('yan'): l=-1
        l+=L.SPACE.get(n.split('.')[0],(0,0))[0]; q+=L.SPACE.get(n.split('.')[0],(0,0))[1]
        dx=l-x0; w=x1-x0+l+q
        if n!='yan': w=max(w,g.bounds[2]+dx+1.5)          # a sign that hangs over on the right
        if n.startswith(('ra.u','ra.ae','lla.uu')) : w=max(w,g.bounds[2]+dx+4)
    for fine in(.25,.26,.3,.21,.5,1.,2.):
        try: out=rings(s,dx,wide,fine); bad=check(out,g,dx)
        except Exception: bad=1e9; out=[]
        if bad<10: break
    else: print('look at',n,'difference',round(bad))
    return n,round(w*U),out,g.bounds
HERE=os.path.dirname(os.path.abspath(__file__)); FAMILY,SINHALA='Wali Pilla Sans','වැලි පිල්ල'
def main(path=HERE+'/../fonts/WaliPillaSans-Regular.ttf',family=FAMILY,sinhala=SINHALA):
    job=[]
    for n,s in SI.items():
        b=n.split('.')[0]; job.append((n,s,pen.WIDE,'si',SI[b] if '.' in n and not n in('ra.u','ra.uu','ra.ae','ra.aee','lla.u','lla.uu') else S['aa'] if n=='aa_al' else None))
    job+= [('m_'+n,s,pen.WIDE,'mark',None) for n,s in MK.items()]
    job+= [(n,s,1.0,'punct' if not chr(int(n[1:],16)).isalnum() else 'la',None) for n,s in LA.items()]+[('dottedcircle',DC,1.0,'dc',None)]
    with Pool() as po: res=po.map(work,job,chunksize=8)
    gl={};adv={};top=[]
    def draw(o):
        p=TTGlyphPen(None); R=lambda q:(round(float(q[0])),round(float(q[1])))
        for st,seg in o:
            p.moveTo(R(st)); z=R(st)
            for c,b in seg:
                b=R(b)
                if b==z and c is None: continue
                p.lineTo(b) if c is None else p.qCurveTo(R(c),b); z=b
            p.closePath()
        return p.glyph()
    for n,w,o,b in res: gl[n]=draw(o); adv[n]=w; top.append((b[3]*U,b[1]*U,n))
    e=TTGlyphPen(None); gl['.notdef']=draw([]); p=TTGlyphPen(None)
    for q in([(120,0),(120,1360),(880,1360),(880,0)],[(240,120),(760,120),(760,1240),(240,1240)]): p.moveTo(q[0]); [p.lineTo(k) for k in q[1:]]; p.closePath()
    gl['.notdef']=p.glyph(); adv['.notdef']=1000
    for n,w in dict(space=540,zwj=0,zwnj=0,zwsp=0,touch=-90).items(): gl[n]=TTGlyphPen(None).glyph(); adv[n]=w
    adv['touch']=0
    cm={k:('m_'+v if v in MK else v) for k,v in cmap.items()}; cm.update({0x20:'space',0xa0:'space',0x200b:'zwsp',0x200c:'zwnj',0x200d:'zwj',0x25cc:'dottedcircle',0x2009:'space'})
    order=['.notdef','space']+[n for n in gl if n not in('.notdef','space')]
    f=FontBuilder(EM,isTTF=True); f.setupGlyphOrder(order); f.setupCharacterMap(cm); f.setupGlyf(gl)
    f.setupHorizontalMetrics({n:(adv[n],getattr(gl[n],'xMin',0) or 0) for n in order})
    f.setupHorizontalHeader(ascent=ASC,descent=-DESC,lineGap=0); ps=family.replace(' ','')
    lic=open(HERE+'/../LICENSE').read(); right=next(l for l in lic.split('\n') if l.startswith('Copyright')); lic=' '.join(lic.split('\n\n',1)[1].split())
    f.setupNameTable(dict(copyright=right,licenseDescription='MIT License. '+lic,licenseInfoURL='https://opensource.org/license/mit',familyName=family,styleName='Regular',uniqueFontIdentifier=f'{VERSION};{ps}-Regular',fullName=family,version=f'Version {VERSION}',psName=ps+'-Regular'))
    if sinhala:                      # Windows' name for people who use it in Sinhala (language 0x045B)
        for i in(1,4): f.font['name'].setName(sinhala,i,3,1,0x045B)
    f.setupOS2(version=4,sTypoAscender=ASC,sTypoDescender=-DESC,sTypoLineGap=0,usWinAscent=ASC,usWinDescent=DESC,sxHeight=1000,sCapHeight=1360,usWeightClass=400,fsSelection=0x40|0x80,fsType=0,achVendID='    ',ulCodePageRange1=1,usDefaultChar=0,usBreakChar=32,usMaxContext=7)
    f.setupPost(underlinePosition=-240,underlineThickness=140); f.font['head'].fontRevision=float(VERSION); f.font['OS/2'].recalcUnicodeRanges(f.font); f.font['OS/2'].recalcAvgCharWidth(f.font)
    g=newTable('gasp'); g.version=1; g.gaspRange={0xFFFF:0x0F}; f.font['gasp']=g
    pr=newTable('prep'); from fontTools.ttLib.tables.ttProgram import Program; pr.program=Program(); pr.program.fromAssembly(['PUSHW[]','511','SCANCTRL[]','PUSHB[]','4','SCANTYPE[]']); f.font['prep']=pr; f.font['maxp'].maxStackElements=8
    addOpenTypeFeaturesFromString(f.font,fea(gl)); f.font.save(path)
    print(path,len(order),'glyphs',os.path.getsize(path),'bytes; highest',sorted(top)[-3:],'lowest',sorted((b,n) for _,b,n in top)[:3])
def fea(gl):
    A='m_al zwj'; has=lambda n:n in gl; q=lambda n:n
    J=[];V=[];Y=[];RP=[];B1=[]
    parts={n:[n] for n in L.CON}; parts.update({k:list(v) for k,v in L.JP.items()})
    for n,p in parts.items():
        t=f' {A} '.join(p)
        if len(p)>1: J.append(f'sub {t} by {n};')
        if has(n+'.r'): J.append(f'sub {t} {A} ra by {n}.r;'); V.append(f'sub {n} {A} ra by {n}.r;'); B1.append(f'sub {n} m_r by {n}.r;')
        RP.append(f'sub {n} m_rep by {n}.rep;')
    J.append(f'sub ja {A} nya by jnya;')
    M=[]
    for n in L.BASE:
        for st in('','.r','.rep'):
            for m in MARK:
                t=n+st+('.' if not st else '_')+m
                if has(n+st) and has(t): M.append(f'sub {n+st} m_{m} by {t};')
    M+= [f'sub yan m_{m} by yan.{m};' for m in L.YAN]+['sub aa m_al by aa_al;','sub ra ae by ra.ae;','sub ra aee by ra.aee;']
    v=lambda c:'v%04X'%c
    C=[f'sub {v(0xd85)} aa by {v(0xd86)};',f'sub {v(0xd85)} ae by {v(0xd87)};',f'sub {v(0xd85)} aee by {v(0xd88)};',f'sub {v(0xd8b)} au by {v(0xd8c)};',f'sub {v(0xd91)} m_al by {v(0xd92)};',f'sub e {v(0xd91)} by {v(0xd93)};',f'sub {v(0xd94)} m_al by {v(0xd95)};',f'sub {v(0xd94)} au by {v(0xd96)};',f'sub {v(0xd8d)} ru by {v(0xd8e)};']
    bases=' '.join(n for n in L.CON)
    nr=' '.join(n for n in L.BASE if n!='ra'); nl='\n'
    lk=lambda n,r:f'lookup {n} {{\n{nl.join(r)}\n}} {n};\n'
    s='languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nlanguagesystem sinh dflt;\n@NR=['+nr+'];\n'
    s+=lk('VOWELS',C)+lk('JOINED',J)+lk('RAKAR',V)+lk('RAPIECE',[f'sub {A} ra by m_r;'])+lk('YANSAYA',[f'sub {A} ya by yan;'])+lk('REPAYA',[f'sub ra {A} by m_rep;'])+lk('SECOND',['sub split_ee by m_al;','sub split_o by aa;','sub split_oo by aa_al;','sub split_au by au;'])
    s+=lk('RASET',B1+RP)+lk('SIGNS',M)+lk('TOUCH',['sub zwj m_al by touch;'])
    s+='''lookup RAKARX { sub @NR' m_al' lookup RAPIECE zwj' ra'; } RAKARX;
lookup YANX { sub [@NR @NR_R yan]' m_al' lookup YANSAYA zwj' ya'; } YANX;
'''
    s=s.replace('@NR=[','@NR_R=['+' '.join(n for n in gl if n.endswith('.r'))+'];\n@NR=[',1)
    for t,k in dict(ccmp='VOWELS',akhn='JOINED TOUCH',rphf='REPAYA',vatu='RAKAR RAKARX YANX',pstf='SECOND',abvs='RASET SIGNS',psts='SECOND SIGNS').items(): s+=f'feature {t} {{\n'+''.join(f'  lookup {x};\n' for x in k.split())+f'}} {t};\n'
    mk=' '.join('m_'+n for n in MK); sp=' '.join(n for n in order_bases(gl))
    s+=f'table GDEF {{ GlyphClassDef [{sp}], , [{mk}], ; }} GDEF;\n'
    return s
def order_bases(gl): return [n for n in gl if not n.startswith('m_') and n not in('.notdef','zwj','zwnj','zwsp')]
if __name__=='__main__': main(*sys.argv[1:2])
