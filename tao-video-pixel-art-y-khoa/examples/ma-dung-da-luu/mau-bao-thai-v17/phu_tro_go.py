"""Just the earlier helper layers used by the published spotting final.
No V1/V3 plot, room, media or renderer dependency.
"""
from PIL import ImageDraw
from types import SimpleNamespace

def build(V):
    path,stroke,go,lengths,along,dot,ring,sparks=(V.path,V.stroke,V.go,V.lengths,V.along,V.dot,V.ring,V.sparks)
    BASE=V.BASE.copy()
    D=ImageDraw.Draw(BASE)
    stroke(D,path((106,221),(151,227,164,218,191,218),(216,220,238,220,250,222)),'#ffc1a8',2)
    stroke(D,path((174,383),(176,392,181,397,185,395)), '#f29c9a',2)
    def focus_marker(d,x,y,k,t,r=21):
     u=(t-k)/.62
     if not 0<=u<1:return
     rr=(.7+.48*u)*r
     ring(d,x,y,rr,'#4c827f',21)
     ring(d,x,y,rr-2,'#b5ead0',20)
     sparks(d,(x,y),t,k,r+5,'#a9dbbd',4,.54)
    WRAP=(8.2,9.0,9.8)

    VASC=[
     path((109,215),(127,208,141,205,148,208),(163,206,173,212,181,209)),
     path((137,207),(142,214,141,218,147,220)),
     path((146,209),(163,200,180,202,194,207)),
     path((183,208),(185,205,193,204,202,207)),
     path((217,223),(227,224,240,222,243,232),(244,240,230,236,226,244)),
     path((245,231),(251,229,255,232,257,237))]

    LINE=path((108,222),(130,222,160,217,189,218),(217,215,240,218,251,222),
     (228,234,225,244,216,262),(205,288,192,313,191,337),(186,362,190,379,184,390))

    def lining(d,t):
     # The existing warm rim is not harmed or torn.
     stroke(d,LINE,'#a45174',7)
     stroke(d,[(x,y-.5) for x,y in LINE],'#e68d96',4)
     stroke(d,[(x,y-.8) for x,y in LINE],'#ffc2a9',2)
     for j,p in enumerate(VASC):
      if j>3:continue
      u=go(t,6.1,8.25)
      if u<=0:continue
      sub=p[:max(2,round(len(p)*u))]
      stroke(d,sub,'#ae6b92',3 if j%2==0 else 2);stroke(d,[(x-.3,y) for x,y in sub],'#efaba8',1)
     if t>=7.25 and t<16:
      for j,k in enumerate(WRAP):
       u=(t-k)/1.49
       if 0<=u<=1:
        i=(1,0,2)[j];p=VASC[i];l=lengths(p)
        x,y=along(p,l,u);dot(d,x,y,1.9,'#ffd5ab','#b56d92')
    d={n:getattr(V,n) for n in ['W','H','NN','FPS','SR','B','BPM','at','sec','go','hit','burst','lerp','path','stroke','lengths','along','dot','sparks','sparkle','project','transform','lead','text']}
    return SimpleNamespace(A=SimpleNamespace(BASE=BASE,focus_marker=focus_marker),V=V,lining=lining,**d)
