"""The numbered charts and the picture of the test text: python3 chart.py [font.ttf folder [other.ttf]]
With another Sinhala font as the third word, its letters stand small and grey beside ours, to compare."""
import os,sys
from PIL import Image,ImageDraw,ImageFont
import letters as L
HERE=os.path.dirname(os.path.abspath(__file__)); F,OUT,NOW=(sys.argv[1:]+[HERE+'/../fonts/WaliPillaSans-Regular.ttf',HERE+'/../docs',''][len(sys.argv)-1:])[:3]; R=ImageFont.Layout.RAQM; S=2; ft=lambda p,s:ImageFont.truetype(p,int(s*S),layout_engine=R)
BG=(250,247,240);INK=(20,30,45);DIM=(130,134,142);RED=(196,84,20); ZW='\u0dca\u200d'; W=1500
name="Wali Pilla Sans 0.3"
class Page:
    def __init__(s,title,sub): s.im=Image.new('RGB',(W*S,6000*S),BG); s.d=ImageDraw.Draw(s.im); s.t((50,28),title,34,INK); s.t((50,78),sub,19,DIM); s.y=120
    def t(s,p,x,z,c,f=None,a='la'): s.d.text((p[0]*S,p[1]*S),x,font=ft(f or F,z),fill=c,anchor=a)
    def head(s,x): s.y+=14; s.t((50,s.y),x,22,RED); s.y+=38
    def grid(s,items,n,cols,h=124,z=62,first=None):
        w=(W-100)/cols
        for i,x in enumerate(items):
            c=i%cols; X=50+c*w; Y=s.y+i//cols*h
            s.d.rounded_rectangle(((X+3)*S,(Y+3)*S,(X+w-3)*S,(Y+h-3)*S),8*S,outline=(224,217,203),width=S,fill=(255,254,250))
            s.t((X+10,Y+7),str(n+i),15,RED); NOW and s.t((X+w-10,Y+24),x,17,DIM,NOW,'rs')
            k=z
            while ft(F,k).getlength(x)>(w-14)*S: k-=2
            s.t((X+w/2,Y+h*.70),x,k,INK,F,'ms')
        s.y+=-(-len(items)//cols)*h; return n+len(items)
    def save(s,f): s.im.crop((0,0,W*S,int((s.y+30)*S))).resize((W,int(s.y+30)),Image.LANCZOS).save(f'{OUT}/{f}',optimize=True); print(f,s.y+30)
ka='ක'; cons=[chr(c) for c in L.CP.values()]
p=Page(f"{name}: every letter, numbered","Does a letter look wrong? Please report its number.")
n=1; p.head("Vowels"); n=p.grid([chr(c) for c in L.vowels()],n,9); p.head("Consonants"); n=p.grid(cons,n,9)
p.head("Signs, shown on number 19"); n=p.grid([ka+chr(c) for c in(0xdca,0xdcf,0xdd0,0xdd1,0xdd2,0xdd3,0xdd4,0xdd6,0xdd8,0xdf2,0xddf,0xdf3)]+[ka+'\u0dd9',ka+'\u0dda',ka+'\u0ddb',ka+'\u0ddc',ka+'\u0ddd',ka+'\u0dde',ka+'\u0d82',ka+'\u0d83',ka+ZW+'ර',ka+ZW+'ය','ර'+ZW+ka],n,9)
p.head("Letters with a form of their own"); n=p.grid(['රු','රූ','රැ','රෑ','ලු','ලූ','ළු','ළූ','ඥා','ශ්‍රී','ක්‍රි','ප්‍රේ','ක්‍රු','ද්‍ර','ය්‍ය','ධ්‍යා','ර්‍ය','ර්‍මි','෴'],n,9)
p.head("Two letters written as one"); n=p.grid([ZW.join(chr(L.CP[x]) for x in v) for v in L.JP.values()]+['න්‍ද්‍ර','ක්‍ෂි','ද්‍ධි','න්‍දු'],n,9)
p.head("Digits, Latin letters and signs"); import latin; n=p.grid(list('0123456789'),n,14,84,46); n=p.grid([c for c in latin.A if c.isalpha()],n,14,84,46); n=p.grid([c for c in latin.A if not c.isalnum()],n,14,84,46)
p.save('letters-1.png'); m=n
p=Page(f"{name}: each letter with its signs, numbered","Does one look wrong? Please report its number.")
A=[c+s for c in cons+[ZW.join(chr(L.CP[x]) for x in v) for v in L.JP.values()] for s in('\u0dca','\u0dd2','\u0dd3','\u0dd4','\u0dd6',ZW+'ර') if not(c=='ර' and s==ZW+'ර')]
n=p.grid(A,n,12,112,50); p.save('letters-2.png'); print(n-1)
T=open(HERE+'/test-text.txt').read().split('\n')[:-1]
p=Page(f"{name}: how the test text should look","Does your screen show something else? Please report it with a picture."); p.y+=6
for l in T:
    x=''; f=ft(F,33)
    for w in l.split(' ')+[None]:
        if w is None or f.getlength(x+' '+w)>(W-100)*S: p.t((50,p.y+40),x,33,INK,F,'ls'); p.y+=60; x=w or ''
        else: x=(x+' '+w).strip()
    p.y+=12
p.save('test-text.png')
