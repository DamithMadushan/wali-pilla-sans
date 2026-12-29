"""The large sample picture: letters drawn with a finger on a sand board. python3 sample.py [font.ttf out.jpg]"""
import os,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); F,OUT=(sys.argv[1:]+[HERE+'/../fonts/WaliPillaSans-Regular.ttf',HERE+'/../docs/sample.jpg'][len(sys.argv)-1:])[:2]; W,H=2400,3000; rng=np.random.default_rng(7); f=lambda s:ImageFont.truetype(F,s,layout_engine=ImageFont.Layout.RAQM)
def noise(w,h,s): return nd.zoom(rng.standard_normal((h//s+3,w//s+3)),s,order=3)[:h,:w]
def light(z,k):                                  # shade of a height field, lamp at the upper left
    gy,gx=np.gradient(z); n=np.dstack([-gx*k,-gy*k,np.ones_like(z)]); n/=np.linalg.norm(n,axis=2,keepdims=True); l=np.array([-.5,-.62,.6]); l/=np.linalg.norm(l); return np.clip(n@l,0,1)
# ---- the board
bw,bh,fr=2120,1420,92; iw,ih=bw-2*fr,bh-2*fr
m=Image.new('L',(iw,ih),0); d=ImageDraw.Draw(m)
d.text((iw/2,ih*.51),'වැලි පිල්ල',font=f(348),fill=255,anchor='ms')
d.text((iw/2,ih*.82),'අ ආ ඇ ඈ ඉ ඊ',font=f(226),fill=255,anchor='ms')
g=np.asarray(m,float)/255; wob=noise(iw,ih,9)*1.6; wob2=noise(iw,ih,9)*1.6; yy,xx=np.mgrid[:ih,:iw]; g=nd.map_coordinates(g,[yy+wob,xx+wob2],order=1)
din=nd.distance_transform_edt(g>.5); dout=nd.distance_transform_edt(g<=.5)
sand=noise(iw,ih,160)*2.2+noise(iw,ih,40)*.9; rim=9*np.exp(-((dout-9)/8.5)**2)*(1+.25*noise(iw,ih,14)); z=sand+rim
grain=nd.gaussian_filter(rng.standard_normal((ih,iw)),.8)*1.0; z=z+grain*1.05
cover=np.clip(1-din/7,0,1)+(nd.gaussian_filter(rng.random((ih,iw)),.9)>.585)*np.clip(1-din/60,.35,1)*(din>0); cover=np.clip(cover,0,1); z=np.where(din>0,z*.35-np.clip(din,0,8)*1.1,z)
sh=light(z,.42)
tone=1+.05*noise(iw,ih,70)+.10*nd.gaussian_filter(rng.standard_normal((ih,iw)),.7); col=np.array([226,196,146.])*tone[...,None]; dark=rng.random((ih,iw))>.985; col[dark]*=.62
s_img=col*(.36+.92*sh)[...,None]
bd=np.array([33,30,29.])*(1+.10*noise(iw,ih,30)[...,None]+.06*noise(iw,ih,5)[...,None]); shade=nd.gaussian_filter((din>0).astype(float),6); wall=np.clip(np.roll(np.roll((dout>0).astype(float),9,0),7,1),0,1); bd=bd*(1-.45*nd.gaussian_filter(wall,3))[...,None]
inn=s_img*cover[...,None]+bd*(1-cover[...,None])
# ---- the wooden frame
def wood(w,h,vert):
    a,b=(h,w) if vert else (w,h); y,x=np.mgrid[:b,:a].astype(float); warp=nd.zoom(rng.standard_normal((b//40+4,a//420+4)),(40,420),order=3)[:b,:a]
    r=np.sin((y*.16+warp*3.2))*.5+.5; fib=nd.gaussian_filter(rng.standard_normal((b,a)),(.7,26))*5; c=np.array([122,74,40.])*(1+.17*(r-.5)+.09*fib)[...,None]; return c.transpose(1,0,2) if vert else c
fm=np.zeros((bh,bw,3)); fm[:fr]=wood(bw,fr,0); fm[-fr:]=wood(bw,fr,0)
for x0 in(0,bw-fr):
    v=wood(fr,bh,1); yy,xx=np.mgrid[:bh,:fr]; e=xx if x0==0 else fr-1-xx; ok=(yy>e)&(bh-1-yy>e); part=fm[:,x0:x0+fr]; part[ok]=v[ok]
yy,xx=np.mgrid[:bh,:bw]; e=np.minimum(np.minimum(xx,bw-1-xx),np.minimum(yy,bh-1-yy)).astype(float); prof=np.where(e<fr,14*np.sin(np.clip(e/fr,0,1)*np.pi)**.45,0); fm*=(.5+.75*light(prof,.5))[...,None]
dg=np.minimum(np.abs(xx-yy),np.minimum(np.abs(xx-(bh-1-yy)),np.minimum(np.abs((bw-1-xx)-yy),np.abs((bw-1-xx)-(bh-1-yy))))); fm[(dg<1.5)&(np.minimum(xx,bw-1-xx)<fr)&(np.minimum(yy,bh-1-yy)<fr)]*=.55
yi,xi=np.mgrid[:ih,:iw]; ao=np.clip(np.minimum(xi/46,yi/60),0,1); ao=.45+.55*ao**.6; vig=1.06-.18*(((xi-iw*.42)/iw)**2+((yi-ih*.4)/ih)**2)*2; fm[fr:-fr,fr:-fr]=inn*(ao*vig)[...,None]
# ---- the page
bgc=np.array([248,243,232.]); page=np.ones((H,W,3))*bgc*(1+.004*rng.standard_normal((H,W,1))); X,Y=(W-bw)//2,130
s=np.zeros((H,W)); s[Y+34:Y+bh+34,X+12:X+bw+12]=1; s=nd.gaussian_filter(s,26)*.42; page*=(1-s)[...,None]; page[Y:Y+bh,X:X+bw]=fm
im=Image.fromarray(np.clip(page,0,255).astype('uint8')); d=ImageDraw.Draw(im); INK=(43,35,30);RED=(176,72,24);DIM=(126,110,94)
def t(y,x,s,c,a='ms',X=W/2): d.text((X,y),x,font=f(s),fill=c,anchor=a)
t(1862,'Wali Pilla Sans',236,INK)
t(2050,'පිරුණු කළේ දිය නොසැලේ',128,RED)
t(2142,'A full pot does not spill.',58,DIM)
d.line((X,2212,W-X,2212),fill=(214,200,178),width=4)
z='්\u200d'
def spread(y,row,size,two):                      # the same room between all of them
    w=[f(size).getlength(c) for c in row]; gap=(bw-sum(w))/(len(row)-1); x=X
    for i,(c,v) in enumerate(zip(row,w)): d.text((x,y),c,font=f(size),fill=RED if two and i%2 else INK,anchor='ls'); x+=v+gap
spread(2462,'ක ඛ ඟ ඤ ණ ඹ ෂ ළ'.split(),205,0)
spread(2742,['ශ'+z+'රී','ක'+z+'ෂ','ප'+z+'රේ','ර'+z+'ය','න'+z+'ද','බෝ','ඥා'],196,1)
t(2905,'AaBbCcDdEe  0123456789',84,DIM)
im.save(OUT,quality=93,subsampling=0); print(im.size)
