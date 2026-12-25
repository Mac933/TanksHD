import numpy as np, cv2
from PIL import Image, ImageFilter
S=4; N=96*S; T=np.radians(32)
tris=[]
def quad(a,b,c,d,col): tris.append((np.array([a,b,c]),col)); tris.append((np.array([a,c,d]),col))
def prism(poly,z0,z1,col,inset=0):
    p=np.array(poly,float); c=p.mean(0)
    top=[(*(q+(c-q)*inset),z1) for q in p]; bot=[(*q,z0) for q in p]; n=len(p)
    for i in range(n): j=(i+1)%n; quad(bot[i],bot[j],top[j],top[i],col)
    for i in range(1,n-1): tris.append((np.array([top[0],top[i],top[i+1]]),col))
def box(x0,x1,y0,y1,z0,z1,col,inset=0): prism([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],z0,z1,col,inset)
def circ(cx,cy,r,n=20): return [(cx+r*np.cos(a),cy+r*np.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
def tube(y0,y1,x,z,r,col,n=12):
    a=np.linspace(0,2*np.pi,n,endpoint=False); ring=lambda y:[(x+r*np.cos(t),y,z+r*np.sin(t)) for t in a]
    A,B=ring(y0),ring(y1)
    for i in range(n): j=(i+1)%n; quad(A[i],A[j],B[j],B[i],col)
    for i in range(1,n-1): tris.append((np.array([B[0],B[i],B[i+1]]),(25,25,28)))
ARM=(196,188,184); DARK=(96,94,98); TRK=(42,40,44); TREAD=(88,84,86); RED=(205,38,34); BR=(132,88,46); GUN=(150,158,166)
W=H=96; OX=48; OY=54
def tracks(xi,xo,y0,y1,h=11):
    for s in (-1,1):
        a,b=sorted((s*xi,s*xo)); box(a,b,y0,y1,0,h,TRK,.08)
        for k in range(y0+3,y1-2,6): box(a+1,b-1,k,k+3,h,h+1.6,TREAD)
        for k in range(y0+8,y1-4,13): box(s*xo-1,s*xo+1,k-4,k+4,2,h-3,(70,68,72),.3)
def render(ang):
    c,s=np.cos(ang),np.sin(ang); R=np.array([[c,-s,0],[s,c,0],[0,0,1]])
    zb=np.full((H*S,W*S),-1e9); img=np.zeros((H*S,W*S,4),np.uint8); sh=np.zeros((H*S,W*S),np.uint8)
    L=np.array([-.5,-.55,.67]); L/=np.linalg.norm(L)
    for v,col in tris:
        w=v@R.T
        g=np.c_[w[:,0]+w[:,2]*.32+OX+2, w[:,1]*np.cos(T)+w[:,2]*.1+OY-8+5]
        cv2.fillPoly(sh,[(g*S).astype(np.int32)],255)
        nrm=np.cross(w[1]-w[0],w[2]-w[0]); nrm/=np.linalg.norm(nrm)+1e-9
        view=np.array([0,np.sin(T),np.cos(T)])
        if nrm@view<0: nrm=-nrm
        k=.5+.68*max(0,nrm@L)
        cc=np.clip(np.array(col)*k,0,255)
        px=(w[:,0]+OX)*S; py=(w[:,1]*np.cos(T)-w[:,2]*np.sin(T)+OY)*S; d=w@view
        x0,x1=int(max(px.min(),0)),int(min(px.max()+1,W*S-1)); y0,y1=int(max(py.min(),0)),int(min(py.max()+1,H*S-1))
        den=(py[1]-py[2])*(px[0]-px[2])+(px[2]-px[1])*(py[0]-py[2])
        if abs(den)<1e-6: continue
        X,Y=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5)
        a=((py[1]-py[2])*(X-px[2])+(px[2]-px[1])*(Y-py[2]))/den
        b=((py[2]-py[0])*(X-px[2])+(px[0]-px[2])*(Y-py[2]))/den
        e=1-a-b; D=a*d[0]+b*d[1]+e*d[2]
        m=(a>=-1e-6)&(b>=-1e-6)&(e>=-1e-6)&(D>zb[y0:y1+1,x0:x1+1])
        zb[y0:y1+1,x0:x1+1][m]=D[m]; img[y0:y1+1,x0:x1+1][m]=(*cc,255)
    # dark edges at depth steps
    solid=img[...,3]>0
    dz=np.zeros((H*S,W*S),bool)
    for ax in (0,1):
        for sh_ in (3,-3): dz|=(np.roll(zb,sh_,ax)-zb>2.5)
    img[...,:3][dz&solid]=(img[...,:3][dz&solid]*.55).astype(np.uint8)
    edge=(cv2.dilate(solid.astype(np.uint8),np.ones((7,7),np.uint8))>0)&~solid
    img[edge]=(14,12,16,255)
    shadow=np.zeros_like(img); shadow[...,3]=(cv2.GaussianBlur(sh,(0,0),5)*.45).astype(np.uint8)
    o=Image.alpha_composite(Image.fromarray(shadow),Image.fromarray(img))
    return o.convert('RGBa').resize((W,H),Image.LANCZOS).convert('RGBA')

d='assets/texture/tanks/'
def sheet(name):
    out=Image.new('RGBA',(W*16,H))
    for i in range(16): out.paste(render(i*np.pi/8),(i*W,0))
    f=d+('' if name=='turret' else 'tank_')+name+'.png'
    assert out.size==Image.open(f).size
    out.save(f); tris.clear()

# light
for s in (-1,1):
    x0,x1=sorted((s*17,s*30))
    box(x0,x1,-30,30,0,11,TRK,.08)
    for k in range(-27,28,6): box(x0+1,x1-1,k,k+3,11,12.6,TREAD)
    for k in (-22,-8,8,22):
        box(s*30-1,s*30+1,k-4,k+4,2,8,(70,68,72),.3)
    fx0,fx1=sorted((s*16,s*27)); box(fx0,fx1,-27,24,13,16,ARM,.12)
    box(*sorted((s*19,s*25)),22,27,13,17.5,RED,.2)
    box(*sorted((s*19,s*25)),-26,-22,16,17.5,DARK)
box(-18,18,-28,29,6,18,ARM,.1)
box(-13,13,13,26,18,20,(172,165,162),.1)
for k in range(-24,-11,4): box(-11,11,k,k+2,18,19.4,DARK)
box(-6,6,20,24,20,21,DARK)
prism(circ(0,-4,16,10),18,27,DARK,.14)
prism(circ(0,-4,13,10),27,31,(178,170,166),.12)
for i in range(7):
    r=10*np.cos(i/7*1.45); prism(circ(0,-7,r),31+i*1.15,32.15+i*1.15,BR,.08)
prism(circ(-1,-8,2.4),39,41,(226,184,104),.3)
box(-5,5,7,13,21,29,DARK,.15)
tube(11,37,0,25,2.6,GUN); tube(34,40,0,25,3.8,DARK)
for x in (-12,11): box(x,x+3,-10,-5,27,32,RED,.2)

sheet('light')

# heavy: wide flat turret, twin guns
tracks(18,31,-31,31,13)
box(-19,19,-30,30,6,17,ARM,.08)
for k in range(-28,-18,4): box(-13,13,k,k+2,17,18.4,DARK)
box(-20,20,-19,14,17,30,(206,199,194),.14)
box(-13,13,-15,6,30,33,(186,178,174),.15)
prism(circ(-7,-7,4.5),33,36,DARK,.2); box(3,10,-11,-3,33,35,(150,140,138),.1)
box(-12,12,14,19,19,28,DARK,.15)
for x in (-6,6): tube(17,39,x,24,2.4,GUN); tube(35,41,x,24,3.4,DARK)
for x in (-20,16): box(x,x+4,-14,-8,30,32,RED,.2)
for x in (-27,22): box(x,x+5,28,32,11,15,RED,.2); box(x,x+5,-30,-26,13,15,DARK)
sheet('heavy')

# kamikaze: four fat drum wheels, blue plate
def wheel(x0,x1,y,z,r):
    a=np.linspace(0,2*np.pi,18,endpoint=False); ring=lambda x:[(x,y+r*np.cos(t),z+r*np.sin(t)) for t in a]
    A,B=ring(x0),ring(x1)
    for i in range(18): j=(i+1)%18; quad(A[i],A[j],B[j],B[i],TRK if i%2 else TREAD)
    for P,x,out in ((A,x0,-1),(B,x1,1)):
        for i in range(1,17): tris.append((np.array([P[0],P[i],P[i+1]]),DARK))
        for rr,col,dx in ((.6,(160,154,152),.6),(.25,(60,58,62),1.2)):
            q=[(x+out*dx,y+r*rr*np.cos(t),z+r*rr*np.sin(t)) for t in a]
            for i in range(1,17): tris.append((np.array([q[0],q[i],q[i+1]]),col))
for s in (-1,1):
    for y in (-17,17):
        a,b=sorted((s*15,s*31)); wheel(a,b,y,13,13)
box(-15,15,-22,22,8,22,(150,146,150),.1)
box(-12,12,-25,-18,12,23,DARK,.15)
box(-11,11,-12,9,22,27,(84,76,168),.14)
for k in (-7,0): box(-9,9,k,k+2,27,28,(130,122,214))
prism(circ(0,17,8,12),22,28,DARK,.15); prism(circ(0,17,4.5,12),28,32,RED,.35)
for x in (-14,10): box(x,x+4,18,23,22,26,RED,.25)
sheet('kamikaze')

# siege: one heavy gun, red stripes
tracks(17,29,-30,29,11)
box(-18,18,-31,27,6,17,ARM,.08)
for k in (-27,-19,-11):
    for x in (-16,9): box(x,x+7,k,k+4,17,18.4,RED)
box(-15,15,-12,14,17,27,(178,170,168),.14)
box(-10,10,-9,6,27,31,DARK,.15)
box(-8,8,10,19,19,31,(112,108,112),.12)
tube(14,40,0,26,5.2,(172,176,182)); tube(36,44,0,26,6.6,DARK)
for y in (22,29): tube(y,y+2.5,0,26,5.8,RED)
for x in (-15,10): box(x,x+5,0,8,27,29,RED,.15)
sheet('siege')

# turret: static round base, rotating head with side pods
W,H,OX,OY=88,104,44,69
prism(circ(0,0,27,24),0,8,(52,48,50),.1); prism(circ(0,0,22,24),8,13,(72,66,68),.12)
prism(circ(0,0,9,12),13,33,DARK,.05)
box(-13,13,-12,13,33,47,(176,168,166),.14)
box(-7,7,-8,7,47,50,DARK,.15)
for s in (-1,1):
    a,b=sorted((s*14,s*25)); box(a,b,-17,13,36,50,(190,182,180),.1); box(a+2,b-2,13,15,40,47,DARK)
    box(a+3,b-3,-17,-12,50,52,RED,.2)
tube(13,37,0,41,2.4,GUN); tube(34,39,0,41,3.2,DARK)
sheet('turret')
