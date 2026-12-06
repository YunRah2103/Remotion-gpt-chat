import os,sys,math,subprocess, argparse, functools, hashlib, json, wave
from pathlib import Path
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont
import cairosvg, io
cv2.setNumThreads(1)
ROOT=Path(__file__).parent
FONT='/usr/share/fonts/opentype/inter/InterDisplay-'; REG='Regular'; MED='Medium'; SEM='SemiBold'
if not Path(FONT+REG+'.otf').exists(): FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans'; REG=''; MED=''; SEM='-Bold'
W,H=1920,1080; S=2
TAU=2*np.pi
clamp=lambda x: np.clip(x,0,1)
def e(x): x=clamp(x);return x*x*(3-2*x)
def mix(a,b,q):return a+(b-a)*q
def interval(t,a,b):return e((t-a)/(b-a))
def xy(x,y):return (round(x*S),round(y*S))
def color(r,g,b):return (b,g,r)
def rounded(im,x,y,w,h,r,c,th=-1):
    x,y=xy(x,y);w,h=xy(w,h);r=round(r*S);r=min(r,w//2,h//2)
    if th<0:
        cv2.rectangle(im,(x+r,y),(x+w-r,y+h),c,-1);cv2.rectangle(im,(x,y+r),(x+w,y+h-r),c,-1)
        for a,b in [(x+r,y+r),(x+w-r,y+r),(x+r,y+h-r),(x+w-r,y+h-r)]:cv2.circle(im,(a,b),r,c,-1,cv2.LINE_AA)
    else:
        p=np.array([(x+r+np.cos(a)*r,y+r+np.sin(a)*r) for a in np.linspace(np.pi,1.5*np.pi,16)]+[(x+w-r+np.cos(a)*r,y+r+np.sin(a)*r) for a in np.linspace(1.5*np.pi,2*np.pi,16)]+[(x+w-r+np.cos(a)*r,y+h-r+np.sin(a)*r) for a in np.linspace(0,.5*np.pi,16)]+[(x+r+np.cos(a)*r,y+h-r+np.sin(a)*r) for a in np.linspace(.5*np.pi,np.pi,16)],np.int32)
        cv2.polylines(im,[p],True,c,max(1,round(th*S)),cv2.LINE_AA)
@functools.lru_cache(512)
def textmask(txt,size,weight):
    f=ImageFont.truetype(FONT+weight+('.otf' if FONT.endswith('-') else '.ttf'),max(8,round(size*S)))
    box=f.getbbox(txt); a=Image.new('L',(max(1,box[2]-box[0]+4),max(1,box[3]-box[1]+4)));ImageDraw.Draw(a).text((2-box[0],2-box[1]),txt,font=f,fill=255);return np.asarray(a)
def paste(im,img,x,y,alpha=1,mask=None):
    x=int(x);y=int(y);h,w=img.shape[:2];x0=max(0,x);y0=max(0,y);x1=min(im.shape[1],x+w);y1=min(im.shape[0],y+h)
    if x1<=x0 or y1<=y0:return
    src=img[y0-y:y1-y,x0-x:x1-x];dst=im[y0:y1,x0:x1]
    if mask is None and alpha>=.999:dst[:]=src;return
    if mask is None:cv2.addWeighted(src,float(alpha),dst,1-float(alpha),0,dst=dst);return
    m=mask[y0-y:y1-y,x0-x:x1-x].astype(np.float32)*(alpha/255);dst[:]=(dst*(1-m[:,:,None])+src*m[:,:,None]).astype(np.uint8)
def text(im,txt,x,y,size=22,weight=REG,c=(238,239,243),alpha=1,center=False):
    if not txt or alpha<=0:return
    m=textmask(txt,size,weight);px,py=xy(x,y);px-=m.shape[1]//2 if center else 0
    a=np.empty((*m.shape,3),np.uint8);a[:]=c;paste(im,a,px,py,alpha,m)
def line(im,a,b,c,th=1):cv2.line(im,xy(*a),xy(*b),c,max(1,round(th*S)),cv2.LINE_AA)
def label(im,title,subtitle,alpha=1,y=432):
    text(im,title,480,y,43,MED,alpha=alpha,center=True);text(im,subtitle,480,y+54,14,REG,(140,151,168),alpha,True)
@functools.lru_cache(1)
def background():
    y,x=np.mgrid[0:H,0:W].astype(np.float32);x=x/W;y=y/H
    l=np.exp(-((x-.47)**2/.22+(y-.32)**2/.37));r=np.sqrt((x-.5)**2+(y-.5)**2); noise=np.random.default_rng(42).normal(0,.65,(H,W));arr=np.empty((H,W,3),np.uint8)
    for i,(a,b) in enumerate([(6,18),(5,12),(5,9)]):arr[:,:,i]=np.clip(a+b*l-4*r+noise,0,255)
    return arr
# Analytic convex lens: independently moving reflection and clear-coat rim, rather than a flat gradient.
N=480;Y,X=np.mgrid[-1.27:1.27:complex(N),-1.27:1.27:complex(N)].astype(np.float32);R=np.hypot(X,Y);A=np.arctan2(Y,X);CA=np.cos(A);SA=np.sin(A)
Z=np.sqrt(np.maximum(0,1-np.minimum(R,1)**2));F=(1-Z)**2.4;inside=clamp((1.004-R)/.008).astype(np.float32);rim=np.exp(-((R-.991)/.013)**2);outer=np.exp(-((R-1.008)/.047)**2);wide=np.exp(-((R-1)/.125)**2);groove=np.exp(-((R-.954)/.008)**2);satin=np.exp(-((X+.32)**2/.46+(Y+.7)**2/.035))*inside

def lens(t,variant=0):
    angle=t*1.55-2.25;light=np.maximum(0,CA*np.cos(angle)+SA*np.sin(angle))**7;op=np.maximum(0,-CA*np.cos(angle)-SA*np.sin(angle))**16
    base=inside*(15+17*Z+F*32+20*satin+4*np.sin(12*R+1.8*np.sin(A*3+t))*F)
    if variant==1:base+=inside*30*np.maximum(0,np.sin(18*R-2.5*t+2*np.cos(A*4)))**10*F
    if variant==2:base+=inside*34*np.maximum(0,np.sin(X*17+Y*7+t*3))**18*F
    flare=(rim*(55+220*light+78*op)+outer*(17+65*light)+wide*(5+16*light)+groove*(12+19*op));a=np.clip(inside+outer*.45+wide*.18,0,1)
    B=np.clip(base*1.24+flare*1.08,0,255);G=np.clip(base*.84+flare*.78,0,255);RR=np.clip(base*.75+flare*.65,0,255)
    image=np.stack([B,G,RR],-1).astype(np.uint8);return image,(a*255).astype(np.uint8)
def orb(im,t,x,y,r,variant=0,bars=1):
    image,mask=lens(t,variant);d=max(2,round(2.54*r*S));image=cv2.resize(image,(d,d),interpolation=cv2.INTER_LINEAR);mask=cv2.resize(mask,(d,d),interpolation=cv2.INTER_LINEAR);cx,cy=xy(x,y);paste(im,image,cx-d//2,cy-d//2,1,mask)
    if bars:
        for j,b in enumerate([.34,.54,.72,.54,.34]):
            v=b*(.78+.22*np.sin(t*5.8+j*1.1));bw=r*.085;xx=x+(j-2)*r*.177;bh=r*v
            rounded(im,xx-bw/2,y-bh/2,bw,bh,bw/2,(255,250,242))
# project planar interface from world coordinates, keeping text on the plane
@functools.lru_cache(4)
def panel_base(kind):
    a=np.zeros((round(290*S),round(610*S),3),np.uint8);a[:]=(20,19,18)
    rounded(a,0,0,609,289,23,(25,24,23));rounded(a,1,1,607,287,22,(52,50,48),.6)
    text(a,'ChatGPT',25,20,15,MED);text(a,'⌄',88,20,12,REG,(150,150,150))
    if kind==0:text(a,'What can I help with?',305,92,31,MED,center=True)
    rounded(a,32,160,546,98,24,(43,41,39));rounded(a,32,160,546,98,24,(69,65,61),.6)
    text(a,'Ask anything',51,176,17,REG,(158,157,154));line(a,(55,231),(68,231),(177,176,175),1);line(a,(61.5,224),(61.5,238),(177,176,175),1)
    text(a,'Tools',92,224,12,REG,(165,165,165));cv2.ellipse(a,xy(507,219),xy(5,10),0,0,360,(178,177,175),max(1,round(S)),cv2.LINE_AA);cv2.ellipse(a,xy(507,222),xy(9,10),0,0,180,(178,177,175),max(1,round(S)),cv2.LINE_AA);line(a,(507,232),(507,237),(178,177,175))
    return a

def plane(im,tex,cx,cy,scale,ang=0,tilt=.0,alpha=1):
    th,tw=tex.shape[:2];w=tw/S*scale;h=th/S*scale;pts=np.array([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]],np.float32);c=np.cos(ang);s=np.sin(ang);x=pts[:,0];y=pts[:,1];xx=x*c-y*s;yy=(x*s+y*c)*np.cos(tilt);z=(x*s+y*c)*np.sin(tilt);pers=850/(850+z);p=np.stack([(cx+xx*pers)*S,(cy+yy*pers)*S],1).astype(np.float32)
    l=max(0,int(p[:,0].min())-2);u=max(0,int(p[:,1].min())-2);r=min(W,int(p[:,0].max())+3);b=min(H,int(p[:,1].max())+3)
    if r<=l or b<=u:return
    src=np.array([[0,0],[tw-1,0],[tw-1,th-1],[0,th-1]],np.float32);m=cv2.getPerspectiveTransform(src,p-np.array([l,u],np.float32));dst=cv2.warpPerspective(tex,m,(r-l,b-u),flags=cv2.INTER_LINEAR);mask=cv2.warpPerspective(np.full((th,tw),255,np.uint8),m,(r-l,b-u),flags=cv2.INTER_LINEAR);paste(im,dst,l,u,alpha,mask)
def opening(im,t,variant=0):
    # All three tests share the same macro to UI match move, different optical surfaces.
    q=interval(t,0,2.65);r=mix(330,33,q);x=mix(465,812,q);y=mix(285,326,q)
    a=interval(t,1.0,2.6)
    if a>.01:
        p=panel_base(0).copy();plane(im,p,480,258,mix(1.65,1.34,q),mix(-.22,-.065,q),mix(.36,.12,q),a)
    orb(im,t,x,y,r,variant)
    if t>2.7: text(im,'',480,470,12)
# procedural image asset: layered cinematic mountain / moon composition
@functools.lru_cache(1)
def landscape():
    w,h=round(500*S),round(270*S);yy,xx=np.mgrid[0:h,0:w].astype(np.float32);x=xx/w;y=yy/h
    halo=np.exp(-((x-.64)**2/.024+(y-.38)**2/.065));a=np.zeros((h,w,3),np.uint8)
    for i,(b,k) in enumerate([(34,105),(20,66),(21,77)]):a[:,:,i]=np.clip(b+k*halo+20*(1-y),0,255)
    moon=np.hypot((x-.64)*w/h,y-.38);m=moon<.165;a[m]=np.stack([np.clip(219+0*y,0,255),np.clip(211-100*(y-.22),0,255),np.clip(249-85*(y-.22),0,255)],-1)[m]
    rng=np.random.default_rng(50)
    for k in range(10):
        Xs=np.linspace(0,1,330);v=np.zeros_like(Xs)
        for j in range(1,14):v+=rng.uniform(-1,1)*np.sin(Xs*j*5+rng.uniform(0,6.28))/(j**1.4)
        ys=.47+k*.041+v*(.09+k*.003);poly=np.column_stack([Xs*(w-1),ys*h]);poly=np.vstack([poly,[[w-1,h-1],[0,h-1]]]).astype(np.int32);c=(int(93-7*k),int(65-5*k),int(65-5*k));cv2.fillPoly(a,[poly],c,cv2.LINE_AA);cv2.polylines(a,[poly[:-2]],False,(min(c[0]+10,255),c[1]+8,c[2]+7),max(1,round(S*.5)),cv2.LINE_AA)
    return a
# Luminous 3D flow volume: perspective projection of thousands of moving curve samples.
u=np.linspace(-1,1,112,dtype=np.float32)[None,:];j=np.arange(116,dtype=np.float32)[:,None];phase=j*2.399963;seed=np.random.default_rng(1)
def ribbons(im,t,amount=1,morph=0,center=(480,260),scale=1):
    theta=phase+u*4.8+t*.31;rad=(.26+.74*np.sin(np.pi*(u+1)/2))*(.55+.45*(j%13)/12)
    X3=u*3.4;Y3=np.sin(theta)*rad*(1.05+.22*np.sin(t*.85+u*6))+.30*np.sin(u*5+t);Z3=np.cos(theta)*rad*1.5+.12*np.cos(t+u*7)
    # entire flow bends, rotates in 3D and then gathers into the voice symbol
    X3=X3*np.ones_like(Y3);rot=.23*np.sin(t*.46);a=X3*np.cos(rot)+Z3*np.sin(rot);z=-X3*np.sin(rot)+Z3*np.cos(rot)
    px=a*(102*scale)/(1+z*.12);py=Y3*(102*scale)/(1+z*.12)
    if morph>0:
        theta2=phase+u*3.1+t*.38;tx=np.cos(theta2)*(100+60*rad)*scale;ty=np.sin(theta2)*(100+60*rad)*scale;px=mix(px,tx,morph);py=mix(py,ty,morph)
    pts=np.stack([(px+center[0])*S,(py+center[1])*S],-1).astype(np.int32)
    overlay=np.zeros_like(im)
    for k in range(len(pts)):
        bright=.42+.58*((k*31)%117)/116;c=(int(210*bright*amount),int(149*bright*amount),int(116*bright*amount));cv2.polylines(overlay,[pts[k]],False,c,max(1,round(S*.55)),cv2.LINE_AA)
        idx=int(((t*.25+k*.137)%1)*(pts.shape[1]-1));p=tuple(pts[k,idx]);cv2.circle(overlay,p,max(1,round(S*1.3)),(int(255*amount),int(220*amount),int(181*amount)),-1,cv2.LINE_AA)
    cv2.add(im,overlay,dst=im)

def film(i,variant=-1):
    t=i/60;im=background().copy()
    if variant>=0:opening(im,t,variant);return im
    if t<3:opening(im,t,0)
    elif t<5:
        q=interval(t,3,4.9);p=panel_base(0).copy();orb(p,t,550,220,24);plane(im,p,480,258,1.34+q*.10,-.065+q*.065,.12*(1-q));
        text(im,'One conversation. Endless possibilities.',480,478,16,REG,(179,188,203),q,True)
    elif t<10:
        q=interval(t,5,8.3);p=panel_base(0).copy();orb(p,t,550,220,24);a=1-interval(t,5.1,7.1)
        if a>.001:plane(im,p,480,258,1.44,-q*.15,.1+q*.45,a)
        # interface modules move independently on offset perspective planes, then converge into the prompt.
        for k,(title,sub) in enumerate([('ChatGPT',''),('What can I help with?',''),('Ask anything','+     Tools'),('Voice','')]):
            f=interval(t,5+k*.14,7.1+k*.19);g=interval(t,8.0+k*.12,9.8+k*.07);ox=[-220,80,-130,205][k];oy=[-140,-55,90,110][k];cx=mix(480+ox*.35,480+ox,f);cy=mix(260+oy*.52,260+oy*1.08,f);cx=mix(cx,480,g);cy=mix(cy,245+(k-1)*37,g);tw=[170,385,385,145][k];th=[48,62,78,48][k]
            tx=np.full((round(th*S),round(tw*S),3),(29,27,26),np.uint8);rounded(tx,0,0,tw-1,th-1,12,(67,62,58),.7);text(tx,title,15,12,20 if k==1 else 16,MED);text(tx,sub,15,43,12,REG,(152,151,150));plane(im,tx,cx,cy,1+.12*f,(-1)**k*.20*f*(1-g),.36*f*(1-g),interval(t,5,5.6)*(1-.65*g))
        # fine connecting paths track the individual interface components as they reassemble
        for k in range(13):
            z=interval(t,5.5+k*.06,7.8+k*.04)*(1-interval(t,8.3,9.9));a=(k-6)*.11;px=480+np.cos(a+1.4)*290*z;py=256+(k-6)*22*z
            if z>.01:
                line(im,(480+(k-6)*7,256),(px,py),(int(80*z),int(67*z),int(53*z)),.55);cv2.circle(im,xy(px,py),max(1,round(S*1.4)),(int(190*z),int(155*z),int(122*z)),-1,cv2.LINE_AA)
        if t>8.5:
            phrase='Create a world beyond the ordinary.';n=round(len(phrase)*interval(t,8.5,9.7));text(im,phrase[:n],480,428,28,MED,alpha=1,center=True)
    elif t<16:
        q=interval(t,10,11.8);g=interval(t,13.2,14.6);text(im,'From an idea',58,58,34,MED,alpha=1-g);text(im,'to something real.',58,100,34,MED,(194,188,181),1-g)
        text(im,'Create a landscape at blue hour.',71,192,17,REG,(155,159,166),1-g)
        text(im,'IMAGE GENERATION',71,231,11,MED,(167,183,220),1-g)
        for k in range(6):
            a=interval(t,10.35+k*.14,11.3+k*.16);line(im,(72,267+k*15),(72+(120+20*np.sin(k*2))*a,267+k*15),(int(95*a),int(79*a),int(66*a)),1)
        tex=landscape().copy();h,w=tex.shape[:2];p=interval(t,10.5,13.3);cut=int(w*p);tex[:,cut:]=(17,16,15)
        if 0<cut<w:cv2.line(tex,(cut,0),(cut,h),(239,210,182),max(2,round(S*2)),cv2.LINE_AA)
        if g<.999:plane(im,tex,mix(670,495,g),mix(261,260,g),mix(.50,.89,q)*(1+.25*g),mix(-.18,.035,q)*(1-g),.14*(1-q),q*(1-g))
        if t>12.9:
            a=interval(t,12.9,13.9)*(1-g);text(im,'A new world, in seconds.',70,411,22,MED,alpha=a);text(im,'Concept  /  Composition  /  Light',70,443,13,REG,(145,157,176),a)
        if g>0:
            a=g*(1-interval(t,15.2,16));panel=np.full((round(290*S),round(530*S),3),(22,20,19),np.uint8);rounded(panel,0,0,529,289,14,(83,71,60),.7)
            text(panel,'workspace  /  visualization.ts',20,16,13,MED,(180,186,198));line(panel,(0,46),(530,46),(58,52,48),.7)
            code=['const signal = data.map(normalize);','const curve = smooth(signal);','render(curve, {','  color: "#93B7FF",','  animate: true','});']
            for k,ln in enumerate(code):
                u0=interval(t,13.3+k*.12,13.85+k*.13);text(panel,str(k+1),17,64+k*23,11,REG,(100,100,102),u0);text(panel,ln[:round(len(ln)*u0)],42,64+k*23,11,MED,(218,190,157),1)
            rounded(panel,275,65,232,191,10,(36,31,28));text(panel,'Signal',292,78,13,MED);text(panel,'+24.8%',292,103,26,MED,(242,235,219))
            for k in range(4):line(panel,(292,154+k*24),(488,154+k*24),(61,49,42),.55)
            points=np.linspace(0,1,70);ys=218-56*points+12*np.sin(points*16-t*1.5)+8*np.sin(points*29+t);n=max(2,round(70*interval(t,14,15.1)));pts=np.array([xy(292+196*x,y) for x,y in zip(points[:n],ys[:n])],np.int32);cv2.polylines(panel,[pts],False,(245,200,156),max(1,round(S*1.5)),cv2.LINE_AA)
            plane(im,panel,480,259,1.22,.035*(1-a),.12*(1-a),a);text(im,'From code to experience.',480,452,30,MED,alpha=a,center=True)
            k=interval(t,15.1,16);ribbons(im,t,k,0,scale=.6+.4*k)
    elif t<22:
        q=interval(t,16,17.2);g=interval(t,20.4,22);ribbons(im,t,1,g,center=(480,245),scale=1.0+.15*np.sin((t-16)*.8));text(im,'Make connections.',480,445,40,MED,alpha=q*(1-g),center=True);text(im,'A new way to explore complexity.',480,494,14,REG,(155,168,188),q*(1-g),True)
        if g>0:orb(im,t,480,245,145*g,1)
    elif t<27:
        q=interval(t,22,24);g=interval(t,25.9,27);r=mix(145,195,q)*(1-.57*g);cy=mix(245,228,q);orb(im,t,480,cy,r,1)
        for k in range(3):
            a=(1-g)*(.38+.25*np.sin(t*1.6+k));radius=(r+17+k*12)*S;cv2.ellipse(im,xy(480,cy),(round(radius),round(radius*.97)),0,(t*61+k*110)%360,(t*61+k*110)%360+42,(int(120*a),int(95*a),int(75*a)),max(1,round(S*.7)),cv2.LINE_AA)
        label(im,'Just say it.','Voice in ChatGPT',interval(t,23.3,24.2)*(1-g),428)
        if g>0:logo(im,480,cy,95*g,g)
    else:
        q=1;fade=1-interval(t,29.55,30);logo(im,480,216,84,q*fade);label(im,'ChatGPT','Beyond the conversation.',q*fade,327);text(im,'UNOFFICIAL CONCEPT FILM',480,502,9,MED,(87,94,105),fade,True)
    return im
@functools.lru_cache(1)
def logomask():
    s=(ROOT/'openai.svg').read_text().replace('<path ','<path fill="white" ',1);a=Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode(),output_width=400,output_height=400))).convert('RGBA');return np.asarray(a)[:,:,3]
def logo(im,x,y,r,a):
    d=max(2,round(r*2*S));m=cv2.resize(logomask(),(d,d),interpolation=cv2.INTER_AREA);c=np.full((d,d,3),(245,242,238),np.uint8);cx,cy=xy(x,y);paste(im,c,cx-d//2,cy-d//2,a,m)

def audio(path):
    fs=48000;t=np.arange(30*fs)/fs;env=np.minimum(1,t/1.4)*np.minimum(1,(30-t)/1.4);left=np.zeros_like(t);right=np.zeros_like(t)
    for i,f in enumerate([55,82.4069,110,164.8138,220,261.6256,329.6276]):
        p=2*np.pi*f*t+.25*np.sin(t*(.4+i*.11));a=.028/(1+i*.19)*(0.55+.45*np.sin(t*.61+i)**2);left+=a*np.sin(p+.2*i);right+=a*np.sin(p-.24*i)
    for at in [0,3,5,10,16,22,27]:
        d=t-at;v=np.maximum(d,0);gate=(d>=0)*np.exp(-v*4.3);hit=.09*gate*np.sin(2*np.pi*(43*v+18*(1-np.exp(-v*10))));left+=hit;right+=hit
        for k,f in enumerate([440,659.25,880]):
            z=t-at-.065*k;v=np.maximum(z,0);tone=.022*(z>=0)*np.exp(-v*2.2)*np.minimum(1,v*35)*np.sin(2*np.pi*f*v);left+=tone;right+=tone*.8
    for at in [4.8,9.8,15.8,21.8,26.8]:
        d=t-at;env2=np.exp(-(d/.36)**2);noise=np.random.default_rng(int(at*100)).normal(0,1,len(t));noise=np.convolve(noise,np.ones(7)/7,mode='same');left+=.035*env2*noise;right+=.032*env2*np.roll(noise,19)
    samples=np.stack([left*env,right*env],1);samples=np.clip(samples,-1,1);samples=(samples*32767).astype('<i2')
    with wave.open(str(path),'wb') as f:f.setnchannels(2);f.setsampwidth(2);f.setframerate(fs);f.writeframes(samples.tobytes())
def render(out,variant,seconds,start=0):
    import multiprocessing as mp
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);aud=out.with_suffix('.wav');cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','60','-i','-']
    if variant<0:audio(aud);cmd+=['-i',str(aud),'-c:a','aac','-b:a','256k']
    cmd+=['-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart',str(out)]
    p=subprocess.Popen(cmd,stdin=subprocess.PIPE);from functools import partial
    with mp.get_context('fork').Pool(3) as pool:
        for j,im in enumerate(pool.imap(partial(film,variant=variant),range(start,start+round(seconds*60)),chunksize=2)):
            p.stdin.write(im.tobytes())
            if j%120==0:print('frame',j,'/',round(seconds*60),flush=True)
    p.stdin.close();assert p.wait()==0
    if aud.exists():aud.unlink()
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--variant',type=int,default=-1);p.add_argument('--width',type=int,default=1920);p.add_argument('--seconds',type=float,default=30);p.add_argument('--still',type=float);args=p.parse_args();W=args.width;H=round(W*9/16);S=W/960
    if args.still is not None:cv2.imwrite(args.out,film(round(args.still*60),args.variant))
    else:render(args.out,args.variant,args.seconds)
