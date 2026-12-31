# original music for TCH Racing, made from plain waveforms: no samples, no outside recordings
# usage: python3 make-music.py [track number]
import numpy as np,sys,os,subprocess,wave
SR=44100;D=os.path.dirname(os.path.abspath(__file__))+'/music/';R=np.random.default_rng(7)
hz=lambda m:440*2**((m-69)/12)
def t_(d):return np.arange(int(d*SR))/SR
def filt(x,lo=None,hi=None):
    n=len(x);F=np.fft.rfft(x);f=np.fft.rfftfreq(n,1/SR);g=np.ones(len(f))
    if hi:g/=np.sqrt(1+(f/hi)**6)
    if lo:g*=1/np.sqrt(1+(lo/np.maximum(f,1e-3))**6)
    return np.fft.irfft(F*g,n)
class Mix:
    def __init__(s,bpm,bars,swing=0):s.b=60/bpm;s.bars=bars;s.n=int((bars*4*s.b+2.5)*SR);s.bus={};s.sw=swing;s.kicks=[]
    def at(s,bar,st):st16=st;return (bar*4+st16/4)*s.b+(s.sw*s.b/4 if int(st16)%2==1 else 0)
    def add(s,bus,x,tm,g=1,pan=0):
        b=s.bus.setdefault(bus,np.zeros((2,s.n)));i=int(tm*SR)
        if i<0 or i>=s.n:return
        x=x[:s.n-i]*g;b[0,i:i+len(x)]+=x*min(1,1-pan);b[1,i:i+len(x)]+=x*min(1,1+pan)
# drums
def kick(d=.32,f0=165,f1=46,cl=.5):
    t=t_(d);p=2*np.pi*(f1*t+(f0-f1)*.035*(1-np.exp(-t/.035)));return np.tanh(1.8*np.sin(p)*np.exp(-t/(d*.42)))+cl*np.exp(-t/.003)*R.standard_normal(len(t))*.4
def snare(d=.24,tone=190):
    t=t_(d);return .5*np.sin(2*np.pi*tone*t)*np.exp(-t/.05)+.8*filt(R.standard_normal(len(t)),900,9000)*np.exp(-t/.075)
def clap(d=.3):
    t=t_(d);e=sum(np.where(t>o,np.exp(-(t-o)/.009),0) for o in(0,.011,.023))+np.where(t>.03,np.exp(-(t-.03)/.08),0)*.8;return filt(R.standard_normal(len(t)),800,7000)*e*.9
def hat(d=.05,o=0):
    d=.28 if o else .09;t=t_(d);return filt(R.standard_normal(len(t)),7500)*np.exp(-t/(.09 if o else .018))
def rim():t=t_(.06);return np.sin(2*np.pi*1700*t)*np.exp(-t/.008)+.5*np.sin(2*np.pi*820*t)*np.exp(-t/.012)
def tom(f=180):t=t_(.25);return np.sin(2*np.pi*(f*t+f*.5*.04*(1-np.exp(-t/.04))))*np.exp(-t/.09)
# tones
def env(t,d,a=.004,r=.03):return np.minimum(1,t/a)*np.clip((d-t)/r,0,1)
def b808(m,d,to=None,drive=2.2):
    t=t_(d);f=np.full(len(t),hz(m))
    if to is not None:k=np.clip((t-d*.55)/.09,0,1);f=hz(m)*(hz(to)/hz(m))**k
    p=2*np.pi*np.cumsum(f)/SR+2.2*(1-np.exp(-t/.02));return np.tanh(drive*np.sin(p)*np.exp(-t/(d*1.1+.15)))*env(t,d,.003,.04)
def bell(m,d=1.2):t=t_(d);f=hz(m);return (np.sin(2*np.pi*f*t+1.6*np.exp(-t/.18)*np.sin(2*np.pi*f*3.5*t))+.3*np.sin(4*np.pi*f*t))*np.exp(-t/.34)*env(t,d)
def saw(m,d,cut=2500,det=.09,v=5,a=.01,r=.08):
    t=t_(d+r);x=sum(2*((hz(m+q)*t+R.random())%1)-1 for q in np.linspace(-det,det,v))/v;return filt(x,None,cut)*env(t,d+r,a,r)
def sq(m,d,cut=5000,vib=0,sl=0):
    t=t_(d);f=hz(m+vib*np.sin(2*np.pi*6*t)+sl*np.exp(-t/.03));p=np.cumsum(f)/SR;return filt(np.tanh(6*np.sin(2*np.pi*p)),None,cut)*env(t,d,.004,.03)*(.5+.5*np.exp(-t/.12))
def cow(m,d=.35):t=t_(d);f=hz(m);return filt(np.sign(np.sin(2*np.pi*f*t))+np.sign(np.sin(2*np.pi*f*1.482*t)),350,5200)*(np.exp(-t/.09)+.25*np.exp(-t/.02))*env(t,d)*.6
def ep(m,d):t=t_(d+.3);f=hz(m);return (np.sin(2*np.pi*f*t+.9*np.exp(-t/.5)*np.sin(2*np.pi*f*t))+.12*np.sin(2*np.pi*f*7*t)*np.exp(-t/.05))*np.exp(-t/1.3)*env(t,d+.3,.006,.25)
def whis(a,b,d):t=t_(d);f=hz(a)*(hz(b)/hz(a))**(t/d);return np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*7*t)))/SR)*env(t,d,.02,.04)
def verb(x,d=1.6,cut=5000):
    n=int(d*SR);out=[]
    for c in(0,1):
        ir=filt(R.standard_normal(n)*np.exp(-t_(d)[:n]/(d*.22)),250,cut);ir/=np.sqrt((ir**2).sum());L=len(x[c])+n;out.append(np.fft.irfft(np.fft.rfft(x[c],L)*np.fft.rfft(ir,L),L)[:len(x[c])])
    return np.array(out)
def duck(m,amt=.6,rel=.16):
    e=np.ones(m.n);k=1-amt*np.exp(-t_(.6)/rel)
    for q in m.kicks:
        i=int(q*SR);s=e[i:i+len(k)];np.minimum(s,k[:len(s)],out=s)
    return e
def out(name,m,gains,wet,ducked=(),lufs=-14,fade=2):
    e=duck(m);y=np.zeros((2,m.n));w=np.zeros((2,m.n))
    for k,b in m.bus.items():
        if k in ducked:b=b*e
        y+=b*gains.get(k,1);w+=b*wet.get(k,0)
    if w.any():y+=verb(w)
    y=np.tanh(y/np.percentile(np.abs(y),99.7)*.95);n=int(fade*SR);y[:,-n:]*=np.linspace(1,0,n)
    f=D+name+'.wav';q=wave.open(f,'wb');q.setnchannels(2);q.setsampwidth(2);q.setframerate(SR);q.writeframes((y.T*30000).astype('<i2').tobytes());q.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-af',('' if lufs>-14 else 'bass=g=-5:f=110,treble=g=6:f=3500,')+f'loudnorm=I={lufs}:TP=-1.5:LRA=9','-ar','44100','-b:a','112k','-map_metadata','-1','-metadata','title='+name.replace('-',' ').title(),D+name+'.mp3'],check=True);os.remove(f)
def trap():
    m=Mix(144,40);roots=[29,29,25,27];mel=[(0,65),(3,68),(6,72),(8,70),(11,68),(14,67)],[(0,65),(3,68),(6,75),(8,72),(11,70),(14,68)],[(0,61),(3,65),(6,68),(8,72),(12,70)],[(0,63),(3,67),(6,70),(8,68),(10,67),(12,63)]
    for b in range(40):
        r=roots[b%4];full=4<=b<20 or 24<=b<38
        for s,n in mel[b%4]:
            m.add('bell',bell(n),m.at(b,s),.5,.25);
            if b>=24:m.add('bell',bell(n+12,.7),m.at(b,s)+.75*m.b*.5,.2,-.35)
        if b>=12:
            for n in(r+24,r+31,r+36+(3 if r==29 else 4)):m.add('pad',saw(n,4*m.b,900,.12),m.at(b,0),.16)
        if full:
            for s in((0,7,10) if b%2==0 else(0,3,10,13)):m.add('k',kick(),m.at(b,s));m.kicks.append(m.at(b,s))
            m.add('s',clap(),m.at(b,8));m.add('s',snare(),m.at(b,8),.5)
            for s,d,to in(((0,6,None),(7,3,None),(10,6,r+12)) if b%2==0 else((0,3,None),(3,6,None),(10,6,r+7))):m.add('b',b808(r+(0 if r>26 else 0),d*m.b/4,to),m.at(b,s))
            for s in range(0,16,2):
                roll={6:3,14:4}.get(s,1) if b%4 in(1,3) else 1
                for q in range(roll):m.add('h',hat(),m.at(b,s)+q*m.b/2/roll,.5 if q else .8,.2)
            if b%4==3:m.add('h',hat(o=1),m.at(b,10),.5)
        elif b>=20:m.add('s',rim(),m.at(b,8),.6)
        if b in(3,23):[m.add('s',snare(),m.at(b,8+s),.25+s*.07) for s in range(8)]
    out('kamote-trap',m,dict(k=1.1,b=.75,s=.75,h=.28,bell=.42,pad=.5),dict(bell=.25,s=.06,pad=.1),('b','pad'))
def budots():
    m=Mix(140,40);roots=[33,33,29,31];A=[(0,81),(2,81),(3,84),(5,81),(6,79),(8,81),(10,76),(11,79),(13,81)];B=[(0,88),(1,86),(3,84),(4,86),(6,81),(8,84),(9,81),(11,79),(12,81),(14,76)]
    for b in range(40):
        r=roots[b%4];brk=20<=b<24;full=b>=4 and not brk
        for s in range(0,16,4):
            if not brk:m.add('k',kick(.28,190,50),m.at(b,s));m.kicks.append(m.at(b,s))
        if full:
            for s in range(2,16,4):m.add('b',b808(r,.42*m.b,None,3),m.at(b,s));m.add('h',hat(o=1),m.at(b,s),.6)
            m.add('b',b808(r+12,.2*m.b,None,3),m.at(b,15),.7)
            for s in(4,12):m.add('s',clap(),m.at(b,s))
        for s,f in((3,210),(6,260),(7,210),(11,300),(14,260),(15,180)):
            if b>=2:m.add('t',tom(f),m.at(b,s),.7,.3 if s%2 else -.3)
        for s in range(16):m.add('h',hat(),m.at(b,s),.28+.2*(s%4==2))
        if b>=4:
            sh={33:0,29:-4,31:-2}[r] if b%4>1 else 0
            for s,n in(B if 12<=b<20 or b>=32 else A):
                if brk and s>8:continue
                m.add('l',sq(n+(sh if n+sh in(69,72,74,76,79,81,84,86,88) else 0),.42*m.b,4200,.15,5),m.at(b,s),.5,.15)
        if b%8==7:m.add('w',whis(76,96,m.b*1.8),m.at(b,8),.5)
        if b%8==0 and b:m.add('w',whis(98,79,m.b*1.2),m.at(b,0),.4)
        if b>=24:
            for n in(r+36,r+43,r+40 if r!=33 else r+39):
                for s in(2,6,10,14):m.add('p',saw(n,.3*m.b,2600),m.at(b,s),.2)
    out('budots-busay',m,dict(k=1.1,b=.62,s=.6,h=.2,t=.42,l=.4,w=.25,p=.55),dict(l=.12,w=.2,s=.05,t=.05),('b','p'))
def drill():
    m=Mix(142,40);roots=[26,26,34,33]
    ph=[[(0,74),(3,77),(6,76),(9,74),(12,69)],[(0,74),(3,77),(6,81),(9,79),(12,77)],[(0,70),(3,74),(6,77),(9,76),(12,74)],[(0,73),(3,76),(6,79),(9,77),(12,76),(14,73)]]
    for b in range(40):
        r=roots[b%4];r=r-12 if r>32 else r;full=4<=b<18 or 22<=b<38
        for s,n in ph[b%4]:m.add('pl',saw(n-12,.32*m.b,1900,.05,3,.004,.12),m.at(b,s),.5,-.2);m.add('pl',bell(n,.6),m.at(b,s),.28,.3)
        for n in(r+36,r+43):m.add('pad',saw(n+(12 if r<24 else 0),4*m.b,700,.15,5,.4,.3),m.at(b,0),.2)
        if full:
            for s in((0,6,11) if b%2==0 else(0,5,10,14)):m.add('k',kick(),m.at(b,s));m.kicks.append(m.at(b,s))
            m.add('s',snare(.2,220),m.at(b,6+2));m.add('s',clap(),m.at(b,8),.5)
            if b%2:m.add('s',snare(.16,240),m.at(b,14),.55)
            for s in(0,3,6,8,11,14):m.add('h',hat(),m.at(b,s),.8,.25)
            for q in range(3):m.add('h',hat(),m.at(b,12)+q*m.b/6,.45,-.25)
            rr=r+(12 if r<24 else 0)
            for s,d,to in((0,5,None),(6,4,rr+12),(11,5,rr+(5 if b%2 else -2))):m.add('b',b808(rr,d*m.b/4,to,2.6),m.at(b,s))
        elif 18<=b<22:
            m.add('s',rim(),m.at(b,8),.7);m.add('h',hat(),m.at(b,4),.5);m.add('h',hat(),m.at(b,12),.5)
    out('red-cliff-drill',m,dict(k=1,b=.78,s=.7,h=.26,pl=.55,pad=.5),dict(pl=.22,s=.07,pad=.1),('b','pad'))
def chill():
    m=Mix(86,24,.28);ch=[(41,(60,64,67,69)),(40,(59,62,67,71)),(38,(60,65,69,72)),(36,(59,64,67,71))]
    ml=[[(0,76),(3,79),(6,81),(10,79)],[(2,74),(6,76),(8,79)],[(0,77),(3,76),(6,72),(10,69)],[(2,71),(6,74),(8,76)]]
    for b in range(24):
        r,c=ch[b%4]
        for i,n in enumerate(c):m.add('e',ep(n,2.2*m.b),m.at(b,0)+i*.012,.4,(-.3,.1,.3,-.1)[i]);m.add('e',ep(n,1.2*m.b),m.at(b,10)+i*.01,.26,(-.3,.1,.3,-.1)[i])
        if b>=2:m.add('b',b808(r,2.2*m.b,None,1.1),m.at(b,0));m.add('b',b808(r+(7 if b%2 else 0),1.1*m.b,None,1.1),m.at(b,10),.8)
        if 4<=b<22 and not 12<=b<14:
            for s in(0,7,10):m.add('k',kick(.26,120,50,.2),m.at(b,s),.9 if s==0 else .7);m.kicks.append(m.at(b,s))
            for s in(4,12):m.add('s',snare(.2,170),m.at(b,s),.7);m.add('s',rim(),m.at(b,s),.3)
            for s in range(0,16,2):m.add('h',hat(),m.at(b,s),.5 if s%4 else .75,.2)
            m.add('h',hat(),m.at(b,15),.4,.2)
        if b>=8:
            for s,n in ml[b%4]:m.add('l',ep(n,1.1*m.b),m.at(b,s),.34,.25);b>=16 and m.add('l',bell(n+12,.9),m.at(b,s)+.03,.12,-.3)
    m.bus['n']=np.array([filt(R.standard_normal(m.n),1200,6000)*.012]*2) # soft vinyl air
    out('balwarte-sunset',m,dict(k=.85,b=.55,s=.5,h=.16,e=.5,l=.6,n=1),dict(e=.18,l=.3,s=.08),('e','b'))
def phonk():
    m=Mix(136,40);roots=[28,28,31,26];c1=[(0,76),(2,76),(3,79),(5,76),(6,83),(8,81),(10,79),(11,76),(13,74),(14,75)];c2=[(0,71),(2,71),(3,74),(5,71),(6,79),(8,78),(10,76),(12,74),(14,71)]
    for b in range(40):
        r=roots[b%4];full=4<=b<20 or 24<=b<39
        for s,n in(c1 if b%4<2 else c2):
            if b>=0:m.add('c',cow(n-(12 if b<4 or 20<=b<24 else 0)),m.at(b,s),.7,.12*(1 if s%2 else -1))
        if full:
            for s in((0,4,8,12) if b>=24 else(0,6,8,14)):m.add('k',kick(.3,200,48,.8),m.at(b,s));m.kicks.append(m.at(b,s))
            for s in(4,12):m.add('s',clap(),m.at(b,s));m.add('s',snare(),m.at(b,s),.5)
            for s in range(0,16,2):m.add('h',hat(o=s%4==2),m.at(b,s),.5)
            for s in((2,6,10,14) if b>=24 else(0,3,6,10)):m.add('b',b808(r,.7*m.b if b<24 else .42*m.b,None,5),m.at(b,s))
        if b>=12:
            for n in(r+24,r+31):m.add('p',saw(n,4*m.b,650,.2,5,.2,.2),m.at(b,0),.24)
        if b in(11,23,31):m.add('w',saw(52,4*m.b,3000,.5,7,3.2*m.b,.05),m.at(b,0),.35)
    out('manggahan-drift',m,dict(k=1.1,b=.6,s=.65,h=.2,c=.5,p=.55,w=.5),dict(c=.14,s=.06,p=.1),('b','p','c'))
def takas(): # comic chase: oompah, xylophone run, siren and slide whistles
    m=Mix(184,20);C=[36,36,41,36,43,36,38,43]
    X=[0,4,7,12,11,7,9,5];
    for b in range(20):
        r=C[b%8];M=[72,76,79,84,83,79,81,77] if r==36 else[77,81,84,89,88,84,86,81] if r==41 else[79,83,86,91,89,86,88,83] if r==43 else[74,77,81,86,84,81,83,77]
        if b>=1:
            for s in(0,8):m.add('b',sq(r+(7 if s else 0),.6*m.b,900),m.at(b,s));m.add('k',kick(.2,150,55),m.at(b,s))
            for s in(4,12):
                [m.add('o',sq(r+n,.25*m.b,2200),m.at(b,s),.4) for n in(24,28 if r!=38 else 27,31)];m.add('s',snare(.12),m.at(b,s))
            for i,n in enumerate(M):m.add('x',bell(n+(12 if b%4==3 else 0),.25),m.at(b,i*2),.6,.2*(-1)**i)
        else:m.add('w',whis(65,96,m.b*3.2),m.at(b,0),.9);[m.add('s',snare(),m.at(b,12+q),.6) for q in range(4)]
        if b%4==0 and b:m.add('w',whis(98,70,m.b*2),m.at(b,0),.6)
        if b%4==2:m.add('w',whis(70,94,m.b*1.4),m.at(b,8),.6)
    t=t_(m.n/SR);f=840+260*np.sin(2*np.pi*.9*t);m.bus['si']=np.array([np.sin(2*np.pi*np.cumsum(f)/SR+.6*np.sin(4*np.pi*np.cumsum(f)/SR))*np.minimum(1,t/2)*.3]*2)
    out('takas',m,dict(b=.5,k=.8,s=.4,o=.45,x=.5,w=.4,si=.22),dict(x=.08,w=.1),(),-13,.6)
def sibak(): # boing, zoom past, two silly honks
    m=Mix(120,1);t=t_(.7);f=170+240*t+70*np.sin(2*np.pi*(11-6*t)*t);m.add('a',np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.3)*env(t,.7),0,.9)
    t=t_(.9);z=filt(R.standard_normal(len(t)),300,3500)*np.exp(-((t-.35)/.16)**2);m.add('a',z,.35,1.1,-.3);m.add('a',whis(91,67,.55),.55,.5,.3)
    for q in(1.2,1.42):
        for n in(58,62):m.add('a',sq(n,.17,2600,0,-3),q,.7)
    m.n=int(2.1*SR);m.bus={k:v[:,:m.n] for k,v in m.bus.items()};out('sibak',m,dict(a=1),dict(a=.05),(),-13,.2)
A=[trap,budots,drill,chill,phonk,takas,sibak]
if __name__=='__main__':[f() for i,f in enumerate(A) if len(sys.argv)<2 or i==int(sys.argv[1])]
