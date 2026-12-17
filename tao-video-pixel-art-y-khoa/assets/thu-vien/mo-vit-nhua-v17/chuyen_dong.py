import math
from component_pixel import nhom
_art=nhom('mo-vit-nhua-v17')
g,v,soft=_art.g,_art.v,_art.soft
TEAR=.63;EXIT=1.93
FPS_PER_BEAT=30*60/142
EXT=25
DELAY=EXT/FPS_PER_BEAT
SNAP_FRAMES=(45,62,71,80)
SNAPS=tuple(f/FPS_PER_BEAT for f in SNAP_FRAMES)
FLIGHT=93/FPS_PER_BEAT
MATCH=6.78+DELAY
TOUCH=(126+EXT)/FPS_PER_BEAT
GLIDE=tuple(k+DELAY for k in (11.15,13.48,15.91))
SEAT=17.07+DELAY
ATTEMPT=18.81+DELAY
UNCLENCH=ATTEMPT+.55
CHECK_FRAMES=38  # three 142-BPM beats, rounded to master frame
CHECK_DELAY=CHECK_FRAMES/FPS_PER_BEAT
CHECK=ATTEMPT+1.57
RELAX=ATTEMPT+1.31+CHECK_DELAY
RESIST_FRAMES=31+CHECK_FRAMES
RESIST_DELAY=RESIST_FRAMES/FPS_PER_BEAT
CLICKS=tuple(k+DELAY+RESIST_DELAY for k in (18.81,21.00,23.23))
LOCK=24.69+DELAY+RESIST_DELAY
REVEAL=26.78+DELAY+RESIST_DELAY
END=31.72+DELAY+RESIST_DELAY
SHIFT=135
TOUCH_X=205.+SHIFT
SIZE=.965
TOUCH_HINGE=TOUCH_X-91.8*SIZE+.34
CAP=.448
def go(t,a,b):return soft((t-a)/(b-a))
def tap(t,k,tail=.41):
 u=(t-k)/tail
 if not 0<=u<=1:return 0
 return math.sin(u*math.pi*2.4)*(1-u)**2
def impulse(t,k,tail=.45):return 1-go(t,k,k+tail) if t>=k else 0
def snap_angle(t):
 # One closed hit, then an intentional reset, then three complete rapid
 # articulations. Integer frame anchors prevent a clack landing on a midpose.
 f=t*FPS_PER_BEAT
 paths=((45,39,42,.78),(62,54,59,.62),(71,64,68,.70),(80,73,77,.81))
 return max(0,sum(a*go(f,begin,peak)*(1-go(f,peak,end)) for end,begin,peak,a in paths))
def attempt(t):
 return go(t,ATTEMPT-.022,ATTEMPT+.34)*(1-go(t,UNCLENCH-.06,UNCLENCH+.44))
def second_attempt(t):
 # A light, discernible lever motion that meets resistance once, stalls,
 # and then disengages. No additional forward movement or extra attempt.
 return go(t,CHECK-.18,CHECK+.27)*(1-go(t,CHECK+.47,CHECK+.93))
def attempt_zoom(t):
 # One legible push into the moving rear lever and nested tips; hold on the
 # moment of resistance, then ease back, without overshoot or oscillation.
 return go(t,CHECK-.26,CHECK+.27)*(1-go(t,CHECK+.74,CHECK+1.70))
def tension(t):
 first=go(t,ATTEMPT-.17,ATTEMPT+.33)
 return first*.82*(1-go(t,RELAX-.32,RELAX+.77))
def state(t):
 return .112*attempt(t)+.077*second_attempt(t)+sum(a*go(t,k-.024,k+.54) for a,k in zip((.31,.34,.35),CLICKS))
def lock_state(t):
 return .163*attempt(t)+.36*second_attempt(t)+.96*(state(t)-.112*attempt(t)-.077*second_attempt(t))+.04*go(t,LOCK-.044,LOCK+.35)
def cutaway_shift(t):
 return round(180*(1-go(t,FLIGHT+.23,MATCH)))
def position(t):
 if t<FLIGHT:
  e=go(t,EXIT-.12,EXIT+1.19)
  return (v(112,169,e),270-35*math.sin(math.pi*e)+40*e),math.pi/2,v(1.27,1.42,e),0
 if t<MATCH:
  u=go(t,FLIGHT,MATCH)
  return (v(169,233,u),310),math.pi/2,v(1.42,SIZE,u),0
 if t<TOUCH:
  u=go(t,MATCH,TOUCH)
  return (min(TOUCH_HINGE-1.05,v(233,TOUCH_HINGE,u)),310),math.pi/2,SIZE,0
 # Each advance has a round acceleration, an easing-out and a short breath;
 # the blade has not spread before it is seated.
 base=.78*go(t,TOUCH,TOUCH+.44)
 for inc,k in zip((24.4,25.9,22.),GLIDE):base+=inc*go(t,k-.15,k+.84)
 return (TOUCH_HINGE+base,310),math.pi/2,SIZE,0
def lens_params(t):
 az=sum(s*go(t,k-.026,k+.45) for s,k in zip((.075,.106,.092),CLICKS))
 if t<FLIGHT:
  # Snap to the corner under tension, track the tear head down, then ease out
  # in the direction of the product. Neither the title nor BG moves.
  macro=go(t,.13,.79)*(1-go(t,EXIT-.14,EXIT+.88))
  down=go(t,TEAR+.02,EXIT-.06)
  reveal=go(t,EXIT-.16,EXIT+.95)
  zz=1.0+.46*macro+.071*go(t,EXIT,EXIT+.52)
  zz+=sum(amp*go(t,k-.057,k+.34) for amp,k in zip((.096,.053,.065,.085),SNAPS))
  xx=171+macro*(37+13*down)+50*reveal+6*go(t,SNAPS[0],SNAPS[-1]+.28)
  xx+=sum(a*tap(t,k,.355) for a,k in zip((1.7,-1.6,1.75,-2.2),SNAPS))
  yy=307+macro*(-20+27*down)+sum(a*tap(t,k,.35) for a,k in zip((1.5,1.4,1.52,1.78),SNAPS))
 elif t<MATCH:
  u=go(t,FLIGHT,MATCH); lag=go(t,FLIGHT+.37,MATCH)
  zz=v(1.371,.68,u)
  xx=v(227,441,lag); yy=v(307,313,u)
 else:
  q=go(t,MATCH+.07,TOUCH+.18)
  adv=sum(g0*go(t,k-.02,k+.61) for g0,k in zip((.12,.116,.103),GLIDE))
  zz=.68+.49*q+adv+az+.061*impulse(t,TOUCH,.57)+.05*go(t,REVEAL-.17,REVEAL+.56)
  wait=go(t,17.18+DELAY,18.48+DELAY)*(1-go(t,ATTEMPT,ATTEMPT+.82))
  xx=441-68*q+16*go(t,GLIDE[0],SEAT)+14*go(t,24.7+DELAY+RESIST_DELAY,REVEAL+.76)-4.4*wait+sum(-1.8*tap(t,k,.49) for k in CLICKS)
  yy=313+sum(2.1*tap(t,k,.49) for k in CLICKS)+2.4*tap(t,TOUCH,.57)
  # Contact pulse, three small graded lens pushes on the *existing* gentle
  # advances, a held resistance shot, then a softer focus at the open view.
  entry=sum(g0*go(t,k-.012,k+.48) for g0,k in zip((.018,.032,.044),GLIDE))
  zz+=.071*impulse(t,TOUCH,.51)+entry
  zz+=.054*go(t,ATTEMPT-.062,ATTEMPT+.34)*(1-go(t,UNCLENCH,UNCLENCH+.93))
  # Commit to the second attempt with an actual closer view, not a shake.
  f=attempt_zoom(t)
  zz+=.281*f
  xx-=15.5*f
  yy+=10.0*f
  zz+=sum(g0*go(t,k-.017,k+.43) for g0,k in zip((.021,.032,.037),CLICKS))
  zz-=.075*go(t,REVEAL,REVEAL+.8)
  xx-=2.25*tap(t,TOUCH,.55)
  xx+=1.7*tap(t,UNCLENCH,.59)
  yy+=1.9*go(t,ATTEMPT-.12,ATTEMPT+.36)*(1-go(t,RELAX,RELAX+.67))
 if t>=FLIGHT:
  (hx,hy),_,hs,_=position(t)
  # Account for the curved rear grip's real extent while the levers are far
  # apart. Keep both complete handles, including during the tight contact push.
  handle_extent=hs*(51-21*lock_state(t))
  xx=min(xx,hx-handle_extent+(175-10)/zz)
 return zz,(xx,yy),(175,326)
