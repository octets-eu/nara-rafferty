"""Makes everything the journal needs out of chapters.py: paper, pictures and fonts in game/base/gfx/book and game/base/fonts, and the data for the game code (code/OpenJK/code/game/dv_book_data.h).
Usage: tools/venv/bin/python tools/ui/make_book.py [map ...]     only the pages of these maps (paper, fonts and small things are made when no map is named); the data for the code is always written
Fonts: Caveat and Uncial Antiqua (SIL Open Font License, tools/ui/fonts); ours are called dv_hand and dv_title because the licence reserves the names."""
import numpy as np, sys, os, math, struct
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops
from scipy.spatial import cKDTree; from scipy import ndimage as nd
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); B=ROOT+'/game/base/'; O=B+'gfx/book/'; SRC=HERE+'/sources/'; T=HERE+'/parts/'; sys.path.insert(0,HERE)
from chapters import CHAPTERS, foes, FOE_Y, FOE_STEP
for d_ in (O,T,B+'fonts'): os.makedirs(d_,exist_ok=True)
ONLY=sys.argv[1:]; ALL=not ONLY
r=np.random.default_rng(4)
def nz(w,h,s,seed): f=nd.gaussian_filter(np.random.default_rng(seed).normal(size=(h,w)),s); return (f-f.mean())/f.std()
def leather(w,h,cell=7.5,col=(74,50,36),seed=1,shine=.55):
    q=np.random.default_rng(seed); n=int(w*h/cell**2); T=cKDTree(q.uniform(0,1,(n,2))*[w+40,h+40]-20); y,x=np.mgrid[0:h,0:w]; d,_=T.query(np.c_[x.ravel(),y.ravel()],k=2,workers=-1); e=np.clip((d[:,1]-d[:,0]).reshape(h,w)/cell,0,1)
    H=nd.gaussian_filter(np.minimum(e*2.2,1)**.7,.8)*2.2+nz(w,h,26,seed+1)*1.6+nz(w,h,5,seed+2)*.35; gy,gx=np.gradient(H); L=np.clip(.62-gx*.55-gy*.75,0,2); sp=np.clip(-gx*.9-gy*1.1,0,1)**2*shine
    t=1+.10*nz(w,h,60,seed+3)[...,None]+.05*nz(w,h,14,seed+4)[...,None]; c=np.array(col)*t*(L[...,None]*1.45)+sp[...,None]*np.array([150,120,92]); return np.clip(c,0,255)
def im(a): return Image.fromarray(np.clip(a,0,255).astype('uint8'))
def vig(w,h,s=.55,p=2.4): y,x=np.mgrid[0:h,0:w]; d=np.maximum(abs(x/w*2-1),abs(y/h*2-1)); rr=np.hypot(x/w*2-1,y/h*2-1)/1.41; return (1-s*rr**p)[...,None]
def stitches(m,box,rad=0,step=26,l=16,wd=5,col=(206,170,116)):
    d=ImageDraw.Draw(m); x0,y0,x1,y1=box
    def seg(a,b):
        n=max(1,int(np.hypot(b[0]-a[0],b[1]-a[1])//step)); ux,uy=(b[0]-a[0])/n,(b[1]-a[1])/n; k=l/np.hypot(ux,uy)
        for i in range(n): p=(a[0]+ux*(i+.2),a[1]+uy*(i+.2)); q=(p[0]+ux*k,p[1]+uy*k); d.line([(p[0]+1,p[1]+3),(q[0]+1,q[1]+3)],fill=(16,9,6),width=wd+2); d.line([p,q],fill=col,width=wd); d.line([(p[0],p[1]-1),(q[0],q[1]-1)],fill=tuple(min(255,c+34) for c in col),width=max(1,wd//3))
    seg((x0,y0),(x1,y0)); seg((x1,y0),(x1,y1)); seg((x1,y1),(x0,y1)); seg((x0,y1),(x0,y0))
def rivet(m,x,y,R=15):
    S=R*4; y_,x_=np.mgrid[-S:S,-S:S]/float(R); d=np.hypot(x_,y_); n=np.clip(1-(d)**2,0,1)**.5; li=np.clip(-x_*.55-y_*.62+n*.62,0,1); c=np.array([188,140,62])*(.32+.95*li)[...,None]+255*np.clip(li-.86,0,1)[...,None]*3.0; a=np.clip((1.02-d)*R,0,1); sh=np.exp(-np.maximum(0,np.hypot(x_-.12,y_-.28)-.8)**2/.12)*.75
    P=Image.new('RGBA',(2*S,2*S),(0,0,0,0)); P.putalpha(Image.fromarray((sh*255).astype('uint8'))); m.paste((10,6,4),(int(x-S),int(y-S)),P.getchannel('A')); m.paste(im(c),(int(x-S),int(y-S)),Image.fromarray((a*255).astype('uint8')))
W,H=1920,1080
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def paper(w,h,seed,col=(233,220,190)):
    f=nz(w,h,1.1,seed)*.014+nz(w,h,5,seed+1)*.010+nz(w,h,70,seed+2)*.022+nz(w,h,220,seed+3)*.02; c=np.array(col)*(1+f[...,None]); s=sm(1.2,2.4,nz(w,h,90,seed+5)); c=c*(1-.10*s[...,None]*np.array([.6,1,1.8])); fi=np.zeros((h,w)); q=np.random.default_rng(seed)
    m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m)
    for _ in range(int(w*h/5200)): x,y,a=q.uniform(0,w),q.uniform(0,h),q.uniform(0,6.3); l=q.uniform(5,17); d.line([(x,y),(x+l*math.cos(a),y+l*math.sin(a))],fill=int(q.uniform(10,42)))
    return c*(1-np.asarray(m.filter(ImageFilter.GaussianBlur(.6)),float)[...,None]/255*.55)
def ground():
    g=Image.open(ROOT+'/tools/island/sources/leafy_grass.jpg').convert('RGB'); g=g.resize((2300,2300),Image.LANCZOS).crop((150,300,150+W,300+H)); g=np.asarray(g.filter(ImageFilter.GaussianBlur(1.6)),float); l=g.mean(2,keepdims=True); g=(l+(g-l)*.75)*np.array([.86,.92,.74])*.62
    p=im(g).convert('RGBA'); hq=Image.open(B+'textures/is/g_heath.png').convert('RGBA'); fq=Image.open(B+'textures/is/g_fern.png').convert('RGBA')
    for i,(x,y,sc,rot,q) in enumerate(((-60,820,2.1,18,hq),(1610,830,2.0,-14,hq),(1700,-120,1.7,170,fq),(-110,-140,1.8,200,fq),(1480,900,1.5,-4,hq),(150,930,1.4,8,fq))):
        t=q.resize((int(256*sc),)*2,Image.LANCZOS).rotate(rot,expand=True,resample=Image.BICUBIC); a_=t.getchannel('A'); t=im(np.asarray(t.convert('RGB'),float)*.62); t.putalpha(a_); t=t.filter(ImageFilter.GaussianBlur(2.2)); p.paste(t,(x,y),t)
    return im(np.asarray(p.convert('RGB'),float)*vig(W,H,.62,2.0))
def shadow(m,mask,off=(0,16),blur=22,dark=.8): s=ImageChops.offset(mask,*off).filter(ImageFilter.GaussianBlur(blur)); m.paste((5,6,3),(0,0),s.point(lambda v:int(v*dark)))
def rr(box,rad): m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle(box,rad,fill=255); return m
# ---- the open book on the grass
def paper_():
    global cx
    G=ground()
    b=G.copy(); cov=rr((52,34,W-52,H-34),34); shadow(b,cov,(0,20),30,.92); L=leather(W,H,8,(96,56,32),31,.65); y_,x_=np.mgrid[0:H,0:W]; ed=np.minimum(np.minimum(x_-52,W-52-x_),np.minimum(y_-34,H-34-y_)); b.paste(im(L*(.45+.55*sm(0,16,ed))[...,None]),(0,0),cov)
    cx=W/2; pg=np.zeros((H,W)); 
    def page(side,grow):
        u=np.clip((x_-cx)*side/(cx-104+grow),0,1.2); wave=15*np.exp(-((u-.10)/.12)**2)-9*np.sin(np.clip(u,0,1)*math.pi)*.9; top=66-wave*-1+0; bot=H-66+wave*.8+grow*.2; jag=1.1*nz(W,H,2.0,40+int(side))
        return (sm(0,2,(x_-cx)*side)*sm(0,2,(cx-104+grow)-(x_-cx)*side+jag)*sm(0,2,y_-top)*sm(0,2,bot-y_)),u
    PA=paper(W,H,51)
    for side in (-1,1):
        for g_ in range(18,0,-3): m,u=page(side,g_); b.paste(im(PA*(.70+.015*g_ if g_%2 else .84)),(0,0),im(m*255).convert('L'))
        m,u=page(side,0); sh=1-.52*np.exp(-u/.035)-.20*np.exp(-u/.13)+.045*np.exp(-((u-.24)/.13)**2)-.10*sm(.86,1.0,u)**2; edg=np.minimum(y_-60,H-60-y_); sh=sh*(1-.10*np.exp(-np.maximum(edg,0)/34.)); b.paste(im(PA*sh[...,None]),(0,0),im(m*255).convert('L'))
    b.resize((2048,2048),Image.LANCZOS).save(O+'spread.jpg',quality=92)
    sd_=ImageChops.offset(cov,0,20).filter(ImageFilter.GaussianBlur(30)).point(lambda v:int(v*.8)); nb=Image.new('RGB',(W,H),(6,6,4)); nb.paste(b,(0,0),cov); nb.putalpha(ImageChops.lighter(cov,sd_)); nb.resize((2048,2048),Image.LANCZOS).save(O+'book.png')          # without the grass, lies over the stopped game
# ---- her watercolours
def kuwahara(a,R):
    a=a.astype(float); l=a.mean(2); bm=[]; bv=[]; sz=R+1
    for ox,oy in ((R//2,R//2),(-(R//2),R//2),(R//2,-(R//2)),(-(R//2),-(R//2))):
        f=lambda z: nd.shift(nd.uniform_filter(z,sz,mode='nearest'),(oy,ox),order=0,mode='nearest'); m1=f(l); bv.append(f(l*l)-m1*m1); bm.append(np.stack([f(a[...,i]) for i in range(3)],2))
    k=np.argmin(np.stack(bv),0); return np.take_along_axis(np.stack(bm),k[None,...,None],0)[0]
def lines(a,s=1.2,g=9.):
    l=a.mean(2); e=nd.gaussian_filter(l,s)-nd.gaussian_filter(l,s*2.1); return np.clip(-e/g,0,1)
def water(f,box,w,h,out,sat=1.25,light=.30,seed=5,ink=.55,gain=1.12,circle=False,brush=(9,7)):
    m=Image.open(f).convert('RGB'); m=(m.crop(box) if box else m).resize((w,h),Image.LANCZOS); m=ImageEnhance.Color(m).enhance(sat); a=np.asarray(m,float); a=np.clip(a*gain,0,255); p=kuwahara(kuwahara(a,brush[0]),brush[1]); p=255-(255-p)*(1-light); ed=nd.gaussian_gradient_magnitude(p.mean(2),1.2); p=p*(1-np.clip(ed/90,0,.35))[...,None]; p=p*(1+.045*nz(w,h,18,seed)[...,None]+.02*nz(w,h,1.2,seed+1)[...,None]); li=lines(np.asarray(m.filter(ImageFilter.GaussianBlur(.8)),float)); li=li*sm(-.6,.6,nz(w,h,12,seed+2)); p=p*(1-ink*li[...,None])+np.array([44,34,30])*ink*li[...,None]
    PP=paper(w,h,seed+7,(240,230,205))/255.; yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(xx,w-1-xx)-26,np.minimum(yy,h-1-yy)-24)+9*nz(w,h,24,seed+3)+3*nz(w,h,5,seed+4); e=np.minimum(e,w*.452-np.hypot(xx-w/2,yy-h/2)+9*nz(w,h,24,seed+3)+3*nz(w,h,5,seed+4)) if circle else e; al=sm(-1,5,e); rim=np.exp(-((e-4)/4.)**2)*.20; r_=im(p*PP*(1-rim[...,None])); r_.putalpha(im(al*250).convert('L')); r_.save(T+out)
# ---- the island as a map, from the data of the land
def island():
    h_=open(ROOT+'/tools/island/draw_island.py').read(); h_=h_[:h_.index('im = base.copy(); g = things(im); frame(g)')].replace('__file__',"ROOT+'/tools/island/draw_island.py'"); ns={'ROOT':ROOT}; exec(h_,ns); mp=ns['base'].copy(); ns['things'](mp); Z=ns['Z']; w,h=1000,732; mp=mp.resize((w,h),Image.LANCZOS); a=np.asarray(ImageEnhance.Color(mp).enhance(1.05),float); Zs=np.asarray(Image.fromarray(Z.astype('float32')).resize((w,h),Image.LANCZOS)); yy,xx=np.mgrid[0:h,0:w]; wob=[yy+3.5*nz(w,h,14,91),xx+3.5*nz(w,h,14,92)]; Zs=nd.map_coordinates(Zs,wob,order=1,mode='nearest'); a=np.stack([nd.map_coordinates(a[...,j],wob,order=1,mode='nearest') for j in range(3)],2); Zs=np.where(Zs>0,Zs,-4.5*nd.distance_transform_edt(Zs<=0)); p=kuwahara(a,5); land_=sm(-6,6,Zs); PP=paper(w,h,90,(233,220,190))
    p=255-(255-p)*.80; coast=np.exp(-((Zs-1)/5.)**2); inkc=np.array([58,42,32]); wash=np.exp(np.minimum(Zs,0)/70.)*(1-land_); out=PP*(1-land_[...,None])*(1-.32*wash[...,None]*np.array([1.0,.62,.42]))+p*PP/255.*land_[...,None]
    for k_ in (1,2,3): zz=np.exp(-((Zs+18*k_**1.3)/ (3.5+1.2*k_))**2)*(1-land_)*(.40/k_); out=out*(1-zz[...,None])+np.array([70,84,92])*zz[...,None]
    li=lines(a,1.0,14)*.5*land_; out=out*(1-li[...,None])+inkc*li[...,None]; out=out*(1-.8*coast[...,None])+inkc*.8*coast[...,None]; al=sm(0,60,np.minimum(np.minimum(np.mgrid[0:h,0:w][1],w-1-np.mgrid[0:h,0:w][1]),np.minimum(np.mgrid[0:h,0:w][0],h-1-np.mgrid[0:h,0:w][0]))); r3=im(out); r3.putalpha(im(al*sm(-190,-60,Zs)*255).convert('L')); r3.save(T+'map.png')
# ---- ink drawing of a stone figure
def figure():
    f=Image.open(SRC+'moai.png').convert('RGB').crop((668,40,940,590)).resize((544,1100),Image.LANCZOS); a=np.asarray(f,float); bgc=np.array([172,182,190]); w,h=f.size; yy,xx=np.mgrid[0:h,0:w]; msk=sm(16,34,np.abs(a-bgc).max(2)); msk=nd.gaussian_filter(nd.binary_fill_holes(nd.binary_opening(msk>.5,iterations=3)).astype(float),1.2); l=nd.gaussian_filter(a.mean(2),3); l2=nd.gaussian_filter(a.mean(2),1.4)
    ln=np.clip((nd.gaussian_filter(l2,3)-l2)/9.,0,1)*.75; out_=np.clip((np.exp(-((msk-.5)/.42)**2)-.27)/.73,0,1)*1.0; jit=5*nz(w,h,26,3); hat=lambda ang,per,th,wd: (np.abs((((xx*math.cos(ang)+yy*math.sin(ang)+jit)/per)%1)-.5)*2>1-wd*sm(th,th-34,l)).astype(float)
    ink=np.maximum.reduce([ln,out_,hat(.8,11,128,.42),hat(-.7,12,98,.40),hat(1.5,10,72,.45)])*np.maximum(msk,out_); ink=nd.gaussian_filter(ink,.7)*(.86+.12*nz(w,h,4,8)); A=np.clip(ink,0,1); wsh=msk*(.20+.34*sm(150,70,l)); Tt=np.clip(A+wsh*(1-A),0,1); col=(np.array([52,38,30])*A[...,None]+np.array([128,118,98])*(wsh*(1-A))[...,None])/np.maximum(Tt,1e-3)[...,None]; r4=im(col); r4.putalpha(im(Tt*255).convert('L')); r4.save(T+'figure.png')
# ---- pressed plants
def plant(fn,w,h,out,off=(5,9)):
    S=3; m=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); fn(ImageDraw.Draw(m),S,w,h); m=m.resize((w,h),Image.LANCZOS); a_=m.getchannel('A'); c_=np.asarray(m.convert('RGB'),float)*(1+.12*nz(w,h,3,w)[...,None]); r_=Image.new('RGBA',(w,h),(0,0,0,0)); s_=ImageChops.offset(a_,*off).filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*.42)); r_.paste((40,28,18),(0,0),s_); mm=im(c_); r_.paste(mm,(0,0),a_); aa=ImageChops.lighter(a_,s_); r_.putalpha(aa); r_.save(T+out)
def heather(d,S,w,h):
    q=np.random.default_rng(12)
    def sprig(x,y,a,L_,n):
        P_=[(x,y)]
        for i in range(n): a+=q.normal(0,.035); x+=L_/n*math.cos(a); y-=L_/n*math.sin(a); P_.append((x,y))
        d.line([(u*S,v*S) for u,v in P_],fill=(96,74,46,255),width=int(3.2*S),joint='curve'); return P_,a
    def bells(P_,fr):
        for i,(x,y) in enumerate(P_):
            t=i/len(P_)
            if t<fr: 
                for sd in (-1,1): a=1.57+sd*.9+q.normal(0,.2); d.line([(x*S,y*S),((x+9*math.cos(a))*S,(y-9*math.sin(a))*S)],fill=(92,98,52,255),width=int(1.8*S))
                continue
            for sd in (-1,1,0):
                a=1.2*sd+1.57+q.normal(0,.35); r_=(8.5-4*t)*q.uniform(.8,1.15); bx,by=x+r_*1.25*math.cos(a),y-r_*math.sin(a); cc=np.array([156,84,128])*(q.uniform(.72,1.18)); d.ellipse([(bx-r_*.62)*S,(by-r_*.8)*S,(bx+r_*.62)*S,(by+r_*.8)*S],fill=tuple(int(min(255,v)) for v in cc)+(255,)); d.ellipse([(bx-r_*.25)*S,(by-r_*.5)*S,(bx+r_*.22)*S,(by)*S],fill=tuple(int(min(255,v*1.25)) for v in cc)+(255,))
    M_,_=sprig(w*.42,h*.97,1.50,h*.86,70); bells(M_,.42)
    for i,sd,L_ in ((14,1,.42),(20,-1,.40),(28,1,.40),(34,-1,.34),(42,1,.26)): P_,_=sprig(*M_[i],1.52-sd*.42,h*L_,40); bells(P_,.30)
def fern(d,S,w,h):
    q=np.random.default_rng(5); n=46; x,y,a=w*.22,h*.97,1.72; P_=[]
    for i in range(n): a-=.010+.0004*i; x+=h*.93/n*math.cos(a); y-=h*.93/n*math.sin(a); P_.append((x,y,a))
    d.line([(u*S,v*S) for u,v,_ in P_],fill=(98,78,42,255),width=int(3*S))
    for i,(x,y,a) in enumerate(P_[7:]):
        t=i/(n-7); L_=w*.40*math.sin(min(1,(t+.10)*1.9)*math.pi/2)*(1-t)**.72+3
        for sd in (-1,1):
            aa=a+sd*(1.12-.35*t)+q.normal(0,.03); m_=max(3,int(L_/6)); cc=np.array([122,116,52])*(.82+.3*q.random())+np.array([26,-8,-6])*q.random()
            for j in range(m_):
                u=(j+.5)/m_; px_,py_=x+L_*u*math.cos(aa),y-L_*u*math.sin(aa)+3*u*u; ll=(9.5*(1-u)**.7+2)*(1-.45*t)
                for s2 in (-1,1): b_=aa+s2*.95; ex,ey=px_+ll*math.cos(b_),py_-ll*math.sin(b_); nx_,ny_=-math.sin(b_)*2.1,-math.cos(b_)*2.1; d.polygon([(px_*S,py_*S),((px_+ll*.55*math.cos(b_)+nx_)*S,(py_-ll*.55*math.sin(b_)+ny_)*S),(ex*S,ey*S),((px_+ll*.55*math.cos(b_)-nx_)*S,(py_-ll*.55*math.sin(b_)-ny_)*S)],fill=tuple(int(np.clip(v,0,255)) for v in cc)+(255,))
            d.line([(x*S,y*S),((x+L_*math.cos(aa))*S,(y-L_*math.sin(aa)+3)*S)],fill=(104,88,44,255),width=int(1.2*S))

# ---- small things: tape, bookmark, tabs with words, dot and cross
HAND=lambda s: (lambda f: (f.set_variation_by_axes([700]), f)[1])(ImageFont.truetype(HERE+'/fonts/Caveat.ttf',s))
UNC=lambda s: ImageFont.truetype(HERE+'/fonts/UncialAntiqua.ttf',s)
INK=(54,39,29); RUST=(138,50,18); CREAM=(251,234,203)
def soft(m,mask,out,sh=.45,off=(2,5),bl=4): w,h=m.size; s_=ImageChops.offset(mask,*off).filter(ImageFilter.GaussianBlur(bl)).point(lambda v:int(v*sh)); r_=Image.new('RGBA',(w,h),(30,20,12,0)); r_.paste(m,(0,0),mask); r_.putalpha(ImageChops.lighter(mask,s_)); r_.save(out); return r_
def blot():          # the page after a death
    w,h=620,560; q=np.random.default_rng(21); yy,xx=np.mgrid[0:h,0:w]; F_=np.zeros((h,w))
    for x,y,R in [(300,270,118),(230,320,70),(385,215,62),(355,345,58)]+[(300+q.normal(0,150),270+q.normal(0,130),abs(q.normal(0,11))+2) for _ in range(60)]: F_+=(R*R)/((xx-x)**2+(yy-y)**2+30)
    F_=F_*(1+.10*nz(w,h,16,9)); an_=np.arctan2(yy-270,xx-300); al=sm(.92,1.02,F_)*0+sm(.92,1.02,F_); lab,nl=nd.label(al>.05); edge_=set(np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]))-{0}; al=al*(~np.isin(nd.grey_dilation(lab,3),list(edge_))); rim=np.exp(-((F_-1.05)/.10)**2)*.4; r5=im(np.array([34,26,34])*(1-.35*rim+.06*nz(w,h,20,8))[...,None]); r5.putalpha(im(al*238).convert('L')); r5.resize((512,512),Image.LANCZOS).save(O+'blot.png')
def marks():          # tick, arrow "I'm here" in 16 directions, its words, the button Go
    S=512; m=Image.new('L',(S,S),0); ImageDraw.Draw(m).line([(70,270),(190,410),(440,90)],fill=255,width=58,joint='curve'); yy,xx=np.mgrid[0:S,0:S]; m=np.asarray(m.filter(ImageFilter.GaussianBlur(9)),float)/255+.10*nz(S,S,14,31); r_=Image.new('RGBA',(S,S),RUST+(0,)); r_.putalpha(im(sm(.42,.58,m)*235).convert('L')); r_.resize((64,64),Image.LANCZOS).save(O+'tick.png')
    for i in range(16):          # 0 points to the right (east), counted against the clock as the game does
        a=math.radians(i*22.5); q=lambda r,w: (S/2+r*math.cos(a+w),S/2-r*math.sin(a+w)); m=Image.new('L',(S,S),0); ImageDraw.Draw(m).polygon([q(205,0),q(190,2.45),q(80,math.pi),q(190,-2.45)],fill=255); hl=m.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(5)); r_=Image.new('RGBA',(S,S),(255,246,222,0)); r_.putalpha(hl); u_=Image.new('RGBA',(S,S),(172,34,20,0)); u_.putalpha(m.filter(ImageFilter.GaussianBlur(1.5))); r_.alpha_composite(u_); r_.resize((128,128),Image.LANCZOS).save(O+'arrow_%02d.png'%i)
    m=Image.new('L',(512,128),0); ImageDraw.Draw(m).text((256,62),"I'm here",fill=255,font=HAND(92),anchor='mm'); r_=Image.new('RGBA',(512,128),(255,246,222,0)); r_.putalpha(m.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(5)).point(lambda v:min(255,int(v*1.5)))); u_=Image.new('RGBA',(512,128),(150,30,16,0)); u_.putalpha(m); r_.alpha_composite(u_); r_.resize((256,64),Image.LANCZOS).save(O+'here.png')
    w,h=512,256; lb=leather(w,h,6,(166,62,30),83,.7); mk_=Image.new('L',(w,h),0); ImageDraw.Draw(mk_).rounded_rectangle((10,12,w-14,h-22),40,fill=255); yy,xx=np.mgrid[0:h,0:w]; ed=np.minimum(np.minimum(xx-10,w-14-xx),np.minimum(yy-12,h-22-yy)); lb=im(lb*(.62+.38*sm(0,16,ed))[...,None]); ImageDraw.Draw(lb).text((w/2-2,h/2-10),'Go',fill=(255,240,210),font=HAND(170),anchor='mm'); soft(lb,mk_,T+'g.png',.55,(4,9),6).resize((256,128),Image.LANCZOS).save(O+'go.png')
HOUSE=(128,170,420,390)          # on the page: x of the house from west to east, height from the street to the roof
def house():          # Empire Day: the house cut open, seven levels, the stairs change sides as in tools/make_empire.py
    k=3; X0,Y0,W_,H_=HOUSE; w,h=int(560*k),int(610*k); m=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(m); q=np.random.default_rng(12); u=lambda x:(X0-64+(x+480)/960*W_)*k; v=lambda z:(Y0-56+H_-z/1248*H_)*k; IK=(58,42,32,235)
    def ink(a,b,wd=3,col=IK):          # a line by hand
        n=max(3,int(math.dist(a,b)/40)); d.line([(a[0]+(b[0]-a[0])*t+q.normal()*1.1,a[1]+(b[1]-a[1])*t+q.normal()*1.1) for t in np.linspace(0,1,n)],fill=col,width=wd*k//2,joint='curve')
    wash=lambda x0,z0,x1,z1,c: d.rectangle((u(x0),v(z1),u(x1),v(z0)),fill=c)
    wash(-480,0,480,1248,(196,178,140,120)); wash(-480,624,480,832,(178,92,52,95))
    for f in range(6):
        for x in (-250,-90,70,230):          # windows, closed ones are dark
            z=208*f+70; wash(x-34,z,x+34,z+92,(214,222,224,210) if f>=3 else (92,82,72,150)); [ink(a,b,2) for a,b in (((u(x-34),v(z)),(u(x+34),v(z))),((u(x-34),v(z+92)),(u(x+34),v(z+92))),((u(x-34),v(z)),(u(x-34),v(z+92))),((u(x+34),v(z)),(u(x+34),v(z+92))))]
        s=-1 if f%2==0 else 1; a,b=(-468,-322) if s<0 else (322,468)          # the flight of stairs that leads up from here
        for i in range(7): x0,x1=a+(b-a)*i/7,a+(b-a)*(i+1)/7; x0,x1=(x0,x1) if s<0 else (a+b-x0,a+b-x1); z0,z1=208*f+208*i/7,208*f+208*(i+1)/7; ink((u(x0),v(z0)),(u(x0),v(z1)),2); ink((u(x0),v(z1)),(u(x1),v(z1)),2)
    for f in range(7): ink((u(-490),v(208*f)),(u(490),v(208*f)),5)
    for x in (-480,480): ink((u(x),v(0)),(u(x),v(1290)),5)
    ink((u(-620),v(-6)),(u(620),v(-6)),4)
    m=m.resize((560*2,610*2),Image.LANCZOS); return m
def small():
    w,h=170,64; yy,xx=np.mgrid[0:h,0:w]; t=np.array([206,186,138])*(1+.05*nz(w,h,6,4)+.03*np.sin(xx/1.6))[...,None]; e=np.minimum(xx-9-3*np.sin(yy*1.9),w-10-xx-3*np.sin(yy*1.7+1)); mk_=Image.fromarray((sm(0,2,e)*sm(0,2,yy-10)*sm(0,2,h-14-yy)*205).astype('uint8')); soft(im(t),mk_,T+'tape.png',.25)
    w,h=720,124; yy,xx=np.mgrid[0:h,0:w]; lb=leather(w,h,6,(150,72,34),81,.8); mk_=Image.new('L',(w,h),0); ImageDraw.Draw(mk_).polygon([(8,10),(w-12,10),(w-52,h/2-2),(w-12,h-18),(8,h-18)],fill=255); ed=np.minimum(yy-10,h-18-yy); lb=im(lb*(.62+.38*sm(0,9,ed))[...,None]*.92); stitches(lb,(24,20,w-78,h-29),step=22,l=13,wd=3,col=(238,202,146)); soft(lb,mk_,T+'b.png',.6,(3,7),5).resize((1024,128),Image.LANCZOS).save(O+'bookmark.png')
    for i,(nm,cc,s) in enumerate((('start',(150,112,44),'Start'),('chapters',(92,58,38),'Chapters'),('options',(62,92,62),'Options'),('quit',(150,60,34),'Quit'))):
        for on in (0,1):         # the selected one is pulled out a little and brighter
            w,h=122,304; yy,xx=np.mgrid[0:h,0:w]; lb=leather(w,h,8,cc,91+i,.55)*(1.35 if on else 1); mk_=Image.new('L',(w,h),0); X=w-6 if on else w-24; ImageDraw.Draw(mk_).rounded_rectangle((-40,10,X,h-22),24,fill=255); ed=np.minimum(np.minimum(X-xx,yy-10),h-22-yy); lb=im(lb*(.6+.4*sm(0,12,ed))[...,None]); d=ImageDraw.Draw(lb); [d.line([(X-14,y),(X-14,y+13)],fill=(222,188,134),width=4) for y in range(36,h-50,22)]
            tx=Image.new('L',(260,70),0); ImageDraw.Draw(tx).text((130,34),s,fill=255,font=HAND(52),anchor='mm'); tx=tx.rotate(-90,expand=True); lb.paste((255,255,255) if on else CREAM,(X-14-78,int(h/2-6-130)),tx); soft(lb,mk_,T+'t.png',.55,(4,8),6).resize((128,256),Image.LANCZOS).save(O+'tab_'+nm+('_on' if on else '')+'.png')
    m=Image.new('RGBA',(512,512),(0,0,0,0)); d=ImageDraw.Draw(m); u=np.array([.7071,.7071]); v=np.array([-.7071,.7071]); o_=np.array([22,22]); q=lambda a,b_: tuple(o_+u*a+v*b_)          # the cursor, a pencil
    d.polygon([q(0,0),q(120,-44),q(120,44)],fill=(222,186,132)); d.polygon([q(0,0),q(62,-23),q(62,23)],fill=(24,20,20))
    for a_,b_,cc in ((-44,-15,(24,84,140)),(-15,15,(52,132,196)),(15,44,(16,60,104))): d.polygon([q(108,a_),q(470,a_),q(470,b_),q(108,b_)],fill=cc)
    d.polygon([q(440,-44),q(520,-44),q(520,44),q(440,44)],fill=(176,138,70)); d.polygon([q(520,-42),q(580,-38),q(580,38),q(520,42)],fill=(196,120,108)); a_=m.getchannel('A'); e1=Image.new('RGBA',(512,512),(24,18,16,0)); e1.putalpha(a_.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.5))); e2=Image.new('RGBA',(512,512),(255,248,228,0)); e2.putalpha(a_.filter(ImageFilter.MaxFilter(29)).filter(ImageFilter.GaussianBlur(2))); e2.alpha_composite(e1); e2.alpha_composite(m); m=e2; a_=m.getchannel('A'); s_=ImageChops.offset(a_,10,16).filter(ImageFilter.GaussianBlur(10)).point(lambda v:int(v*.5)); r_=Image.new('RGBA',(512,512),(20,12,6,0)); r_.putalpha(s_); r_.alpha_composite(m); r_.resize((128,128),Image.LANCZOS).save(O+'pencil.png')
    w,h=512,64; yy,xx=np.mgrid[0:h,0:w]; a=sm(5,2.5,np.abs(yy-32+1.6*nz(w,h,22,5)))*sm(2,8,xx)*sm(w-2,w-8,xx)*.75; r_=Image.new('RGBA',(w,h),(255,255,255,0)); r_.putalpha(im(a*255)); r_.save(O+'slider.png')          # white, the menu gives the colour
    y,x=np.mgrid[0:64,0:64]; a=sm(1.5,-1.5,np.hypot(x-32,y-32)-22-1.5*nz(64,64,5,8)); r_=Image.new('RGBA',(64,64),(255,255,255,0)); r_.putalpha(im(a*255).convert('L')); r_.save(O+'thumb.png')
    marks()
    y,x=np.mgrid[0:64,0:64]; n=nz(64,64,4,3); a=sm(1.5,-1.5,np.hypot(x-32,y-32)-20-2.5*n); r_=Image.new('RGBA',(64,64),RUST+(0,)); r_.putalpha(im(a*240)); r_.save(O+'dot.png')
    m=Image.new('L',(256,256),0); d=ImageDraw.Draw(m); d.line([(48,52),(120,126),(206,210)],fill=255,width=30,joint='curve'); d.line([(208,46),(130,120),(50,204)],fill=255,width=28,joint='curve'); m=m.filter(ImageFilter.GaussianBlur(6)).point(lambda v:max(0,min(255,(v-105)*6))).resize((128,128),Image.LANCZOS); r_=Image.new('RGBA',(128,128),RUST+(0,)); r_.putalpha(m); r_.save(O+'cross.png')
# ---- fonts: 96 units high; the screen of the game is 640 x 480 stretched to a wide one, so the letters are made narrower
def font(name,f,px,size):
    cs=[chr(c) for c in range(33,127)]+[bytes([c]).decode('cp1252') for c in range(128,256) if c not in (129,141,143,144,157,160,173)]; W_,H_=size; S=Image.new('L',size,0); d=ImageDraw.Draw(S); k=96./px; q=.75; asc=int(px*1.0); x=y=2; rowh=0; G=[(0,0,0,0,0,0.,0.,0.,0.)]*256; P_=5
    for c in cs:
        l,t,r,b=d.textbbox((0,0),c,font=f,anchor='ls'); w,h=r-l+2*P_,b-t+2*P_
        if x+w>W_-2: x=2; y+=rowh+2; rowh=0
        assert y+h<H_, (name,'does not fit',c)
        d.text((x+P_-l,y+P_-t),c,fill=255,font=f,anchor='ls'); G[c.encode('cp1252')[0]]=(round(w*k*q),round(h*k),round(f.getlength(c)*k*q),round((l-P_)*k*q),round((P_-t)*k),x/W_,y/H_,(x+w)/W_,(y+h)/H_); x+=w+2; rowh=max(rowh,h)
    G[32]=(0,0,round(f.getlength(' ')*k*q),0,0,0.,0.,0.,0.); r_=Image.new('RGBA',size,(255,255,255,0)); r_.putalpha(S); r_.save(B+f'fonts/{name}.png')
    o=b''.join(struct.pack('<4hi4f',*g) for g in G)+struct.pack('<5h',96,round(asc*k),round(asc*k),0,0); open(B+f'fonts/{name}.fontdat','wb').write(o+b'\0'*(-len(o)%4))
# ---- the pages. Units are those of the drawing 1280 x 720; a page picture covers one box of it
LEFT=(64,56,560,610)
class Page:
    def __init__(s,box,size): s.b=box; s.k=2.0; s.size=size; s.m=Image.new('RGBA',(int(box[2]*2),int(box[3]*2)),(0,0,0,0))
    def put(s,p,x,y,w,h,rot=0):
        t=p.convert('RGBA').resize((int(w*2),int(h*2)),Image.LANCZOS); t=t.rotate(rot,expand=True,resample=Image.BICUBIC); s.m.alpha_composite(t,(max(0,int((x+w/2-s.b[0])*2-t.width/2)),max(0,int((y+h/2-s.b[1])*2-t.height/2))))
    def note(s,x,y,t,size,col=INK,rot=0,f=None,lh=1.16):
        fo=(f or HAND)(int(size*2)); L=t.split('\n'); w=int(max(fo.getlength(l) for l in L))+40; h=int(size*2*lh*len(L))+40; m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m)
        for i,l in enumerate(L): d.text((20,20+size*2*(lh*i+.88)),l,fill=255,font=fo,anchor='ls')
        t_=Image.new('RGBA',(w,h),col+(0,)); t_.putalpha(m); t_=t_.rotate(rot,expand=True,resample=Image.BICUBIC); s.m.alpha_composite(t_,(int((x-s.b[0])*2-20),max(0,int((y-s.b[1])*2-20-(t_.height-h)/2))))
    def save(s,name): s.m.resize(s.size,Image.LANCZOS).save(O+name)
def part(n): return Image.open(T+n+'.png')
def src(f): return os.path.normpath(SRC+f)
def scrap(w,h,seed):          # a torn piece of paper as mask
    yy,xx=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(xx-10,w-14-xx),np.minimum(yy-10,h-18-yy))+3*nz(w,h,8,seed)+1.2*nz(w,h,2,seed+1); return im(sm(0,2.5,e)*255).convert('L')
def slip(lines,stamp,seed):
    w,h=400,130+62*len(lines)+(60 if stamp else 0); m=im(paper(w,h,seed,(238,228,204))*(.97 if stamp else 1)); d=ImageDraw.Draw(m); d.text((w/2,62),lines[0],fill=INK,font=UNC(42),anchor='mm'); d.line([(50,98),(w-54,98)],fill=INK,width=3)
    for i,l in enumerate(lines[1:]): d.text((w/2 if stamp else 50,150+58*i),l,fill=INK,font=HAND(44),anchor='mm' if stamp else 'lm')
    if stamp:
        t=Image.new('L',(260,110),0); g=ImageDraw.Draw(t); g.rounded_rectangle((8,8,252,102),16,outline=255,width=7); g.text((130,55),stamp,fill=255,font=UNC(54),anchor='mm'); t=ImageChops.multiply(t,im(200+60*nz(260,110,3,seed+5)).convert('L')).rotate(14,expand=True,resample=Image.BICUBIC); m.paste((150,40,30),(w-t.width-10,h-t.height-22),t)
    return soft(m,scrap(w,h,seed+9),T+'slip.png',.5,(3,8),6)
def cloth(f,box,seed):
    m=Image.open(src(f)).convert('RGB'); m=m.crop(box) if box else m; w=420; h=int(w*m.height/m.width); m=m.resize((w,h),Image.LANCZOS); yy,xx=np.mgrid[0:h,0:w]; fr=np.minimum(np.minimum(xx-14-5*nz(w,h,1.3,seed),w-18-xx-5*nz(w,h,1.3,seed+1)),np.minimum(yy-12-4*nz(w,h,1.3,seed+2),h-20-yy-4*nz(w,h,1.3,seed+3))); return soft(im(np.asarray(m,float)*(.93+.05*nz(w,h,30,seed)[...,None])),im(sm(0,2,fr)*255).convert('L'),T+'cloth.png',.5,(3,7),5)
def picture(c,seed):
    f,box,sat,light,gain=c['picture'][:5]; br=(c['picture']+((9,7),))[5]; m=Image.open(src(f)); bw,bh=(box[2]-box[0],box[3]-box[1]) if box else m.size; w=1000; h=int(w*bh/bw); water(src(f),box,w,h,'w.png',sat,light,seed,.5,gain,brush=br); a=w/h; W_=min(492,300*a); return part('w'),W_,W_/a
def taped(p,c,seed,y=84,mid=None):
    w_,W_,H_=picture(c,seed); x=338-W_/2; p.put(w_,x,y,W_,H_,1.6); p.put(part('tape'),x-20,y-10,96,36,38); p.put(part('tape'),x+W_-76,y-20,96,36,-34); return x,y,W_,H_
def pages(c,i):
    n=c['map']; P=Page(LEFT,(1024,1024)); y=100
    if c.get('picture'): x,y0,W_,H_=taped(P,c,5+10*i); y=y0+H_+16
    if c.get('quote'): P.note(150,y,c['quote'],29,rot=1.5)
    k=c.get('keep')
    if k:
        kind,data,note=k; y=max(y+82,424)
        if kind in ('heather','fern'): h=min(228,664-y); P.put(part(kind),110,y,h*.543 if kind=='heather' else h*.59,h,-12)
        else:
            q=slip(*data,40+i) if kind=='slip' else cloth(*data,40+i); W_=176; H_=min(W_*q.height/q.width,650-y); W_=H_*q.width/q.height; P.put(q,104,y+4,W_,H_,5)
        P.note(312 if kind not in ('heather','fern') else 262,566,note,22,RUST,3)
    P.save('page_'+n+'.png')
    P=Page(LEFT,(1024,1024))
    if c.get('place'): P.note(96,78,c['place'],31,f=UNC)
    ch=c.get('chart'); R=None
    if ch and ch[0]=='house': P.m.alpha_composite(house()); R=HOUSE; P.note(150,132,'the roof, X-wing',22,RUST); P.note(300,340,'the rifle',19,RUST); P.note(150,574,'the street, the parade',22,RUST)
    elif ch and ch[0]=='island': island(); R=(92,150,500,366); P.put(part('map'),*R,0)
    elif ch: f,box,ro=ch[:3]; water(src(f),box,1000,1000,'w.png',.95,.22,61+i,.35,1.12,ro,(ch+((9,7),))[3]); R=(128,136,420,420); P.put(part('w'),*R,0)
    elif c.get('picture'): x,y0,W_,H_=taped(P,c,5+10*i,150); R=(x,y0,W_,H_)
    if c.get('chartnote'): t,x,y=c['chartnote']; P.note(x,y,t,24,RUST,4)
    P.save('chart_'+n+'.png')
    return R
def loose():          # for controls, settings and quit
    figure()
    for n,w,h,rot in (('fern',118,200,-38),('figure',140,283,-3)): P=Page((0,0,220,300),(512,512)); P.put(part(n),40,(300-h)/2,w,h,rot); P.save(n+'.png')
    w=256; yy,xx=np.mgrid[0:w,0:w]; d=(xx+yy)-w*1.02+3*nz(w,w,14,17); tri=sm(-1.5,1.5,d)          # the corner of the page, folded: below it the next page, on it the back of this one
    fold=(xx>w*.18)&(yy>w*.18); s=np.clip(d/(w*.5),0,1); under=np.array([196,180,146])*(1-.45*np.exp(-np.maximum(d,0)/18.))[...,None]; back=sm(0,2,d)*sm(w*.42,w*.40,d); flap=np.array([246,236,210])*(1-.30*np.exp(-np.maximum(d,0)/9.)-.12*s)[...,None]; a_=tri*sm(w*.16,w*.18,xx)*sm(w*.16,w*.18,yy); col=under*(1-back[...,None])+flap*back[...,None]; r_=im(col); r_.putalpha(im(a_*255).convert('L')); r_=r_.resize((128,128),Image.LANCZOS); r_.save(O+'corner_next.png'); r_.transpose(Image.FLIP_LEFT_RIGHT).save(O+'corner_prev.png')
# ---- the closed book, first picture while the game starts (make_menus.py packs it as menu/splash.jpg)
def cover():
    OUT=ROOT+'/scratch-images/cover.png'
    X0,Y0,X1,Y1=560,42,1352,1022; yy,xx=np.mgrid[0:H,0:W]
    b=ground()
    # tabs look out on the right, as in the open book
    block=rr((X0+10,Y0+16,X1+20,Y1+16),16); shadow(b,ImageChops.lighter(block,rr((X0,Y0,X1,Y1),26)),(10,24),34,.95)
    for i,cc in enumerate(((150,112,44),(92,58,38),(62,92,62),(150,60,34))):
        y=Y0+70+i*222; bx=(X1-30,y,X1+62,y+190); m=rr(bx,20); shadow(b,m,(5,9),7,.6); L=leather(W//4,H//4,8,cc,91+i,.55); t=np.tile(L,(4,4,1))[:H,:W]; ed=np.minimum(np.minimum(bx[2]-xx,yy-bx[1]),bx[3]-yy); b.paste(im(t*(.6+.4*sm(0,12,ed))[...,None]),(0,0),m); d=ImageDraw.Draw(b); [d.line([(bx[2]-13,q),(bx[2]-13,q+12)],fill=(222,188,134),width=4) for q in range(y+22,y+172,21)]
    # the edge of the pages
    lay=np.where(xx-X1>yy-Y1,xx,yy); P_=paper(W,H,51)*(.66+.16*np.sin(lay*1.9+nz(W,H,30,5)*.8)+.05*nz(W,H,1.5,6))[...,None]; b.paste(im(P_*np.array([1.12,1.0,.80])),(0,0),block)
    # back cover, a thin line under the pages
    bk=ImageChops.subtract(rr((X0,Y0+22,X1+28,Y1+26),22),rr((X0,Y0,X1+21,Y1+17),16)); b.paste(im(leather(W,H,8,(70,40,24),32,.4)),(0,0),bk)
    # front cover with what is pressed into it
    cov=rr((X0,Y0,X1,Y1),26); sh=ImageChops.offset(cov,5,7).filter(ImageFilter.GaussianBlur(6)); b.paste((12,7,4),(0,0),ImageChops.multiply(sh,ImageChops.lighter(block,cov)).point(lambda v:int(v*.75)))
    L=leather(W,H,8,(104,60,34),31,.6); ed=np.minimum(np.minimum(xx-X0,X1-xx),np.minimum(yy-Y0,Y1-yy)); L=L*(.42+.58*sm(0,18,ed))[...,None]
    g=xx-(X0+92); L=L*(1-.62*np.exp(-(g/9.)**2)+.20*np.exp(-((g-17)/8.)**2)+.16*np.exp(-((g+44)/22.)**2))[...,None]          # the groove beside the spine
    S=2; cxx,TXT=(X0+92+X1)//2+4,Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(TXT)
    def word(t,y,f): d.text((cxx*S,y*S),t,fill=255,font=f,anchor='mm')
    word('Nara',206,UNC(128*S)); word('Rafferty',330,UNC(100*S)); word('topples the Empire',802,UNC(46*S))
    # two braids wound to a ring, a cross to aim in it
    def strand(ph):
        p=[]
        for a in np.linspace(0,2*math.pi,1441): R=138+15*math.sin(15*a+ph); p.append(((cxx+R*math.cos(a))*S,(578+R*math.sin(a))*S))
        return p
    for ph in (0,2*math.pi/3,4*math.pi/3): d.line(strand(ph),fill=255,width=int(6.5*S),joint='curve')
    for u,v in ((1,0),(-1,0),(0,1),(0,-1)): d.line([((cxx+u*26)*S,(578+v*26)*S),((cxx+u*104)*S,(578+v*104)*S)],fill=255,width=5*S)
    d.ellipse(((cxx-6)*S,572*S,(cxx+6)*S,584*S),fill=255)
    for r0 in (62,): d.ellipse(((cxx-r0)*S,(578-r0)*S,(cxx+r0)*S,(578+r0)*S),outline=255,width=4*S)
    fr=(X0+136,Y0+44,X1-44,Y1-44); d.rounded_rectangle([v*S for v in fr],18*S,outline=255,width=4*S)
    M=np.asarray(TXT.resize((W,H),Image.LANCZOS),float)/255
    D=nd.gaussian_filter(M,2.2); gy,gx=np.gradient(D); rel=np.clip((gx*.55+gy*.8)*5,-1,1)          # pressed in: dark above, light below
    L=L*(1-.55*np.clip(nd.gaussian_filter(M,5)-M*.2,0,1)*.7)[...,None]
    wear=sm(-3.0,-1.5,nz(W,H,1.3,71)+.9*nz(W,H,16,72)); sheen=1.02+.20*np.sin((xx*.6+yy)/170.)+.06*nz(W,H,3,73)
    gold=np.array([226,176,92])*(sheen*(1+.5*rel))[...,None]; a=(M*(.45+.55*wear))[...,None]; L=L*(1+.55*rel*(1-M))[...,None]; L=L*(1-a)+gold*a
    f=im(L); stitches(f,(X0+112,Y0+20,X1-20,Y1-20),step=26,l=16,wd=4,col=(200,160,104))
    d2=ImageDraw.Draw(f)
    for i,t in enumerate(('An unofficial fan project.','Needs Star Wars Jedi Knight: Jedi Academy.')): d2.text((cxx+1,888+i*34+2),t,fill=(30,16,8),font=HAND(31),anchor='mm'); d2.text((cxx,888+i*34),t,fill=(232,204,160),font=HAND(31),anchor='mm')
    b.paste(f,(0,0),cov)
    b=im(np.asarray(b,float)*vig(W,H,.35,3)); b.resize((2048,2048),Image.LANCZOS).save(O+'cover.jpg',quality=93)
# ---- go
if ALL or not os.path.exists(T+'tape.png'): small(); plant(heather,250,460,'heather.png'); plant(fern,330,560,'fern.png'); loose()
if ALL or not os.path.exists(O+'cover.jpg'): cover()
if ALL: paper_(); font('dv_hand',HAND(118),118,(1024,2048)); font('dv_title',UNC(116),116,(2048,2048))
old={}
try:
    import json; old=json.load(open(T+'rects.json'))
except Exception: pass
for i,c in enumerate(CHAPTERS):
    if ALL or c['map'] in ONLY or c['map'] not in old: old[c['map']]=pages(c,i); print(c['map'],'ok',flush=True)
json.dump(old,open(T+'rects.json','w'))
# ---- where a place of the level lies on its map: x = a[0] + a[1] * x, y = a[2] + a[3] * y, for the house y = a[2] + a[3] * height. The last number is 1 for the house
def place(n):
    if n=='village': k=420*2048/5400/1798; return (128+420*(1024-250)/1798,k,136+420*(1024-250)/1798,-k,0)          # own_top_village.png: 5400 units on 2048 dots, cut at 250
    if n=='giants': k=420/5120; return (338,k,346,-k,0)
    if n=='payday2': k=420/5400; return (338,k,346,-k,0)
    if n=='island': MX=28800/2+900; k=500/(2*MX); return (342,k,333,-366/(2050/2800*2*MX),0)
    if n=='empire': return (338,HOUSE[2]/960,HOUSE[1]+HOUSE[3],-HOUSE[3]/1248,1)
    return (0,0,0,0,0)
STRUCT='''#pragma once
#define BK_DOTS	28
#define BK_TASKS	7
#define BK_FOES	8
#define BK_FOE_BOX	45
#define BK_FOE_SIZE	25
#define BK_NIL_SIZE	22

typedef struct
{
	const char	*map, *title;
	bool		campaign;
	const char	*task[BK_TASKS + 1][2];	// open and done, ends with NULL
	int			dots;
	float		dot[BK_DOTS][2];
	float		place[5];				// from the level to its map on the page, see place() in make_book.py
	struct { const char *kind; float x, y; }	foe[BK_FOES + 1];	// scribbles of the enemies, ends with NULL
} bookChapter_t;
'''
# ---- the scribbles of the enemies
from scribbles import FIG, scribble
for k in FIG: scribble(k,128).save(O+'foe_%s.png'%k)
# ---- the data for the game
q_=lambda s: '"'+s.replace('\\','\\\\').replace('"','\\"')+'"' if s else 'NULL'
o=['// written by tools/ui/make_book.py out of tools/ui/chapters.py, do not edit',STRUCT,'static const bookChapter_t bkChapters[] = {']
for c in CHAPTERS:
    R=old[c['map']] or (92,150,500,366); pt=[(R[0]+R[2]*x,R[1]+R[3]*y) for x,y in c.get('route') or []]; D=[]
    if pt:         # dots with equal distances
        s=np.r_[0,np.cumsum([math.dist(a,b) for a,b in zip(pt,pt[1:])])]; sp=np.linspace(0,s[-1],int(np.clip(s[-1]/17,5,28))); from scipy.interpolate import PchipInterpolator as PI; X=PI(s,[p[0] for p in pt])(sp); Y=PI(s,[p[1] for p in pt])(sp); D=list(zip(X,Y))
    t=[(x,x) if isinstance(x,str) else x for x in c.get('tasks') or []]; assert len(t)<=7,(c['map'],'more than seven tasks')
    o.append('\t{ %s, %s, %s, { %s }, %d, { %s }, { %s }, { %s } },'%(q_(c['map']),q_(c['title']),'false' if c.get('extra') else 'true',', '.join('{ %s, %s }'%(q_(a),q_(b)) for a,b in t+[(None,None)]),len(D),', '.join('{ %.1ff, %.1ff }'%p for p in D) or '{ 0, 0 }',', '.join('%.6ff'%p for p in place(c['map'])),', '.join('{ %s, %d, %d }'%(q_(k),x,FOE_Y-FOE_STEP*(foes(c)[-1][2]-l)) for k,x,l in foes(c))+(', ' if foes(c) else '')+'{ NULL, 0, 0 }'))
o.append('};'); open(ROOT+'/code/OpenJK/code/game/dv_book_data.h','w').write('\n'.join(o)+'\n'); print('ok',len(CHAPTERS),'chapters')
