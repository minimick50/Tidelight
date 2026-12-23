"""The music of Tidelight, played by nobody: every piece is written out below and made from sine waves.
  python3 tools/music.py            all of it      python3 tools/music.py isle under      just these
A piece is a Track (tempo, bars, beats in a bar) that notes are laid on. It loops without a seam, because what runs over the end comes in again at the start."""
import numpy as np, subprocess, os, sys, tempfile
from scipy import signal
SR=44100
OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'audio','')
rng=np.random.default_rng(11)

def mtof(m): return 440.0*2**((m-69)/12)
NOTE={'C':0,'Db':1,'C#':1,'D#':3,'F#':6,'G#':8,'A#':10,'D':2,'Eb':3,'E':4,'F':5,'Gb':6,'G':7,'Ab':8,'A':9,'Bb':10,'B':11}
def n(s):
    # 'D5' 'Bb4'
    name=s[:-1]; o=int(s[-1]); return 12*(o+1)+NOTE[name]

def env_adsr(L,a,d,s,r,sus_len=None):
    a=int(a*SR); d=int(d*SR); r=int(r*SR)
    e=np.zeros(L)
    if sus_len is None: sus_len=L-r
    sus_len=max(sus_len,a+d)
    e[:a]=np.linspace(0,1,a,endpoint=False) if a>0 else 0
    e[a:a+d]=np.linspace(1,s,d,endpoint=False)
    e[a+d:sus_len]=s
    rl=min(r,L-sus_len)
    if rl>0: e[sus_len:sus_len+rl]=np.linspace(s,0,rl)
    return e

def pluck(f,dur,bright=1.0,decay=1.6):
    L=int((dur+decay*1.5)*SR); t=np.arange(L)/SR
    y=np.zeros(L)
    for h in range(1,9):
        amp=(1/h**1.3)*(bright if h>2 else 1)
        y+=amp*np.sin(2*np.pi*f*h*(1+0.0006*h*h)*t)*np.exp(-t*(1.2+h*0.9)/decay)
    y*=np.minimum(1,t/0.004)
    return y*0.35

def bell(f,dur):
    L=int((dur+2.5)*SR); t=np.arange(L)/SR
    y=np.zeros(L)
    for r,a,dk in [(1,1,1.2),(2.76,0.4,2.2),(5.4,0.2,3.5),(8.93,0.1,5)]:
        y+=a*np.sin(2*np.pi*f*r*t)*np.exp(-t*dk)
    return y*np.minimum(1,t/0.002)*0.25

def flute(f,dur,vib=5.0):
    L=int((dur+0.3)*SR); t=np.arange(L)/SR
    v=1+0.004*np.sin(2*np.pi*vib*t)*np.minimum(1,t/0.4)
    ph=np.cumsum(2*np.pi*f*v/SR)
    y=np.sin(ph)+0.25*np.sin(2*ph)+0.08*np.sin(3*ph)
    br=rng.standard_normal(L)*0.03
    b,a=signal.butter(2,[f*0.8/(SR/2),min(0.99,f*3/(SR/2))],'band'); br=signal.lfilter(b,a,br)
    e=env_adsr(L,0.06,0.1,0.8,0.25,int(dur*SR))
    return (y+br*4)*e*0.22

def saw(f,t):
    return 2*((f*t)%1)-1

def pad(freqs,dur,cut=1800,att=0.6,rel=1.2):
    L=int((dur+rel)*SR); t=np.arange(L)/SR
    y=np.zeros(L)
    for f in freqs:
        for det in (-0.006,0.0,0.007):
            y+=saw(f*(1+det),t+rng.random())
    b,a=signal.butter(2,cut/(SR/2)); y=signal.lfilter(b,a,y)
    e=env_adsr(L,att,0.3,0.85,rel,int(dur*SR))
    return y*e*0.05/len(freqs)**0.5

def strings(f,dur,cut=1400):
    L=int((dur+0.5)*SR); t=np.arange(L)/SR
    v=1+0.003*np.sin(2*np.pi*5.5*t)
    ph=np.cumsum(f*v/SR)
    y=sum(2*((ph*(1+d)+rng.random())%1)-1 for d in (-0.004,0.004))
    b,a=signal.butter(2,cut/(SR/2)); y=signal.lfilter(b,a,y)
    e=env_adsr(L,0.15,0.2,0.8,0.4,int(dur*SR))
    return y*e*0.08

def bass(f,dur,stacc=False):
    L=int((dur+0.2)*SR); t=np.arange(L)/SR
    y=np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t)+0.1*saw(f,t)
    e=env_adsr(L,0.005,0.08 if stacc else 0.2,0.4 if stacc else 0.8,0.1,int(dur*SR*(0.5 if stacc else 0.95)))
    return y*e*0.3

def kick(level=1.0):
    L=int(0.5*SR); t=np.arange(L)/SR
    f=45+90*np.exp(-t*30)
    y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*7)
    return y*0.7*level

def timp(f=65,level=1.0):
    L=int(1.4*SR); t=np.arange(L)/SR
    y=(np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.5*t)+0.25*np.sin(2*np.pi*f*2.0*t))*np.exp(-t*3.2)
    nz=rng.standard_normal(L)*np.exp(-t*40)*0.3
    return (y+nz)*0.5*level

def hat(level=1.0,open_=False):
    L=int((0.25 if open_ else 0.06)*SR); t=np.arange(L)/SR
    y=rng.standard_normal(L); b,a=signal.butter(2,6000/(SR/2),'high'); y=signal.lfilter(b,a,y)
    return y*np.exp(-t*(12 if open_ else 60))*0.12*level

def shaker(level=1.0):
    L=int(0.09*SR); t=np.arange(L)/SR
    y=rng.standard_normal(L); b,a=signal.butter(2,[3000/(SR/2),9000/(SR/2)],'band'); y=signal.lfilter(b,a,y)
    return y*np.sin(np.pi*t/t[-1])*0.08*level

def waves(L,level=1.0):
    y=rng.standard_normal(L)
    b,a=signal.butter(2,[200/(SR/2),2200/(SR/2)],'band'); y=signal.lfilter(b,a,y)
    t=np.arange(L)/SR
    period=L/SR/round(L/SR/7.0)
    m=(0.5+0.5*np.sin(2*np.pi*t/period))**2
    return y*m*0.05*level

def reverb(x,secs=2.2,mix=0.25):
    L=int(secs*SR); t=np.arange(L)/SR
    ir=rng.standard_normal(L)*np.exp(-t*3.0/secs*2.3)
    b,a=signal.butter(1,5000/(SR/2)); ir=signal.lfilter(b,a,ir)
    ir/=np.sqrt((ir**2).sum())
    out=np.zeros_like(x)
    for ch in range(x.shape[1]):
        N=len(x)
        # circular convolution so the loop stays seamless
        X=np.fft.rfft(x[:,ch]); I=np.fft.rfft(ir,N)
        out[:,ch]=np.fft.irfft(X*I,N)
    return x*(1-mix)+out*mix*1.4

class Track:
    def __init__(s,bpm,bars,beats_per_bar):
        s.bpm=bpm; s.beat=60/bpm; s.bars=bars; s.bpb=beats_per_bar
        s.L=int(round(bars*beats_per_bar*s.beat*SR)); s.buf=np.zeros((s.L,2))
    def add(s,y,beat,pan=0.0,gain=1.0):
        i=int(round(beat*s.beat*SR))%s.L
        l=np.cos((pan+1)*np.pi/4); r=np.sin((pan+1)*np.pi/4)
        n=len(y)
        end=i+n
        if end<=s.L:
            s.buf[i:end,0]+=y*l*gain; s.buf[i:end,1]+=y*r*gain
        else:
            k=s.L-i
            s.buf[i:,0]+=y[:k]*l*gain; s.buf[i:,1]+=y[:k]*r*gain
            rest=y[k:]
            while len(rest)>0:
                m=min(len(rest),s.L)
                s.buf[:m,0]+=rest[:m]*l*gain; s.buf[:m,1]+=rest[:m]*r*gain
                rest=rest[m:]

def write(name,buf,master=0.9,loud=None,q='5'):
    """loud: how loud it is on the whole, in dB, instead of how high its highest point is"""
    buf=buf/ (np.abs(buf).max()+1e-9)*master
    if loud is not None:
        buf=buf*10**((loud-20*np.log10(np.sqrt((buf**2).mean())))/20)
        over=np.abs(buf).max()
        if over>1.0: buf=np.tanh(buf/over*1.3)/np.tanh(1.3)*0.92
    buf=np.tanh(buf*1.2)/np.tanh(1.2)
    raw=os.path.join(tempfile.gettempdir(),'%s.f32'%name)
    buf.astype(np.float32).tofile(raw)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','f32le','-ar',str(SR),'-ac',str(buf.shape[1]),'-i',raw,'-c:a','libvorbis','-q:a',q,OUT+name+'.ogg'],check=True)
    os.remove(raw)

def chord_notes(root,kind):
    iv={'m':[0,3,7],'M':[0,4,7],'sus':[0,5,7],'m7':[0,3,7,10],'M7':[0,4,7,11]}[kind]
    return [root+i for i in iv]

def parse_mel(s):
    out=[]
    for tok in s.split():
        if tok=='|': continue
        nm,d=tok.split(':')
        out.append((None if nm=='r' else n(nm),float(d)))
    return out

# ================= TITLE =================
def title():
    T=Track(78,32,3)
    prog=[('D3','m'),('D3','m'),('Bb2','M'),('C3','M'),('D3','m'),('F3','M'),('C3','M'),('A2','M'),
          ('D3','m'),('D3','m'),('Bb2','M'),('C3','M'),('F3','M'),('C3','M'),('D3','m'),('D3','m')]
    mel=parse_mel("A4:1 D5:1 E5:1 | F5:2 E5:1 | D5:1 C5:1 Bb4:1 | C5:3 | D5:1 A4:1 D5:1 | F5:1 G5:1 A5:1 | G5:2 E5:1 | E5:3 |"
                  " A5:1 G5:1 F5:1 | E5:1 D5:1 E5:1 | F5:1 E5:1 D5:1 | C5:2 A4:1 | C5:1 D5:1 F5:1 | E5:1.5 D5:0.5 C5:1 | D5:3 | r:3")
    for rep in range(2):
        b0=rep*16*3
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k)
            T.add(pad([mtof(x) for x in notes],3*T.beat,cut=1500),b0+i*3,0,1.0 if rep else 0.8)
            T.add(bass(mtof(n(r)-12),2.8*T.beat),b0+i*3,0,0.9)
            arp=[notes[0]+12,notes[1]+12,notes[2]+12,notes[1]+12,notes[2]+12,notes[0]+24]
            for j,a in enumerate(arp):
                T.add(pluck(mtof(a),0.5*T.beat,0.6,1.1),b0+i*3+j*0.5,-0.4+0.15*(j%3),0.45)
        b=b0
        for m,d in mel:
            if m is not None:
                if rep==0:
                    T.add(flute(mtof(m),d*T.beat*0.95),b,0.2,0.9)
                else:
                    T.add(flute(mtof(m),d*T.beat*0.95),b,0.2,0.8)
                    T.add(bell(mtof(m+12),d*T.beat),b,-0.2,0.25)
            b+=d
    T.buf[:,0]+=waves(T.L,0.9); T.buf[:,1]+=waves(T.L,0.9)
    write('music_title',reverb(T.buf,2.6,0.32))

# ================= DAY =================
def day():
    T=Track(104,32,3)
    prog=[('G3','M'),('G3','M'),('C3','M'),('D3','M'),('E3','m'),('C3','M'),('A2','m'),('D3','M'),
          ('G3','M'),('B2','m'),('C3','M'),('G3','M'),('E3','m'),('A2','m'),('D3','sus'),('D3','M')]
    mel=parse_mel("D5:1 G5:1 A5:1 | B5:2 A5:1 | G5:1 E5:1 G5:1 | A5:3 | B5:1 A5:1 G5:1 | E5:2 D5:1 | E5:1 G5:1 E5:1 | D5:3 |"
                  " G5:1 A5:1 B5:1 | D6:2 B5:1 | C6:1 B5:1 A5:1 | G5:3 | E5:1 G5:1 A5:1 | C6:1 B5:1 A5:1 | A5:2 F#5:1 | G5:3")
    for rep in range(2):
        b0=rep*48
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k)
            T.add(bass(mtof(n(r)-12),1.0*T.beat),b0+i*3,0,0.8)
            T.add(bass(mtof(n(r)-5),0.8*T.beat,True),b0+i*3+2,0,0.5)
            for j in (1,2):
                for x in notes:
                    T.add(pluck(mtof(x+12),0.3*T.beat,0.8,0.7),b0+i*3+j,-0.3,0.28)
            if rep==1:
                T.add(pad([mtof(x+12) for x in notes],3*T.beat,cut=2200,att=0.3),b0+i*3,0,0.6)
            for j in range(6):
                T.add(shaker(1.0 if j%2==0 else 0.6),b0+i*3+j*0.5,0.5)
        b=b0
        for m,d in mel:
            if m is not None:
                if rep==0:
                    T.add(pluck(mtof(m),d*T.beat,1.0,1.4),b,0.15,0.9)
                    T.add(bell(mtof(m+12),d*T.beat),b,-0.2,0.18)
                else:
                    T.add(flute(mtof(m),d*T.beat*0.92,5.5),b,0.15,0.85)
            b+=d
    T.buf[:,0]+=waves(T.L,0.6); T.buf[:,1]+=waves(T.L,0.6)
    write('music_day',reverb(T.buf,2.0,0.22))

# ================= NIGHT =================
def night(name='music_night',bpm=96,boss=False):
    bars=16
    T=Track(bpm,bars,4)
    prog=[('D2','m'),('D2','m'),('Bb1','M'),('A1','M'),('D2','m'),('F2','M'),('G2','m'),('A1','M'),
          ('D2','m'),('D2','m'),('Bb1','M'),('C2','M'),('G2','m'),('Bb1','M'),('A1','M'),('A1','M')]
    mel=parse_mel("r:4 | A3:2 Bb3:1 A3:1 | F3:3 G3:1 | E3:4 | r:2 D4:1 E4:1 | F4:2 E4:1 D4:1 | Bb3:2 C4:2 | A3:4 |"
                  " r:4 | A3:2 Bb3:1 C4:1 | D4:3 E4:1 | F4:2 G4:2 | A4:2 G4:1 F4:1 | E4:2 D4:2 | C#4:4 | E4:4")
    for i,(r,k) in enumerate(prog):
        root=n(r)
        notes=chord_notes(root,k if not (r=='A1') else 'M')
        T.add(strings(mtof(root+12),4*T.beat,900),i*4,-0.3,1.0)
        T.add(strings(mtof(notes[1]+24),4*T.beat,1100),i*4,0.3,0.7)
        T.add(pad([mtof(x+24) for x in notes],4*T.beat,cut=900,att=1.0),i*4,0,0.7)
        for j in range(8):
            T.add(bass(mtof(root),0.45*T.beat,True),i*4+j*0.5,0,0.55 if j%2 else 0.75)
        T.add(timp(mtof(root+12) if mtof(root+12)>50 else 60,1.0),i*4,0,0.9)
        if boss:
            T.add(timp(70,0.8),i*4+2.5,0,0.7)
            T.add(kick(0.9),i*4+1,0)
            T.add(kick(0.9),i*4+3,0)
            T.add(timp(60,0.6),i*4+3.5,0,0.6)
            if i%2==1:
                for x in notes:
                    T.add(strings(mtof(x+36),0.6*T.beat,2500),i*4+3,0,0.5)
        else:
            T.add(kick(0.6),i*4+2,0)
        for j in range(8 if not boss else 16):
            T.add(hat(0.8 if j%2==0 else 0.5),i*4+j*(0.5 if not boss else 0.25),0.4)
    b=0
    for m,d in mel:
        if m is not None:
            T.add(strings(mtof(m+(12 if boss else 0)),d*T.beat*0.95,1800),b,0.1,1.1)
            T.add(bell(mtof(m+24),d*T.beat),b,-0.3,0.12)
        b+=d
    write(name,reverb(T.buf,2.4,0.28))

# ================= VICTORY =================
def victory():
    T=Track(92,8,4)
    prog=[('D3','M'),('G3','M'),('A3','M'),('D3','M'),('B2','m'),('G3','M'),('A3','M'),('D3','M')]
    mel=parse_mel("A4:1 D5:1 F#5:1 A5:1 | B5:2 A5:1 G5:1 | F#5:1 E5:1 A5:2 | F#5:4 | D5:1 F#5:1 B5:2 | G5:1 B5:1 D6:2 | C#6:2 E6:2 | D6:4")
    for i,(r,k) in enumerate(prog):
        notes=chord_notes(n(r),k)
        T.add(pad([mtof(x) for x in notes],4*T.beat,cut=2400,att=0.2),i*4,0,1.0)
        T.add(bass(mtof(n(r)-12),3.8*T.beat),i*4,0,0.8)
        T.add(timp(mtof(n(r)-12)+20,0.6),i*4,0)
        for j in range(8):
            T.add(pluck(mtof(notes[j%3]+12),0.5*T.beat,0.9,0.8),i*4+j*0.5,-0.3,0.35)
    b=0
    for m,d in mel:
        if m is not None:
            T.add(flute(mtof(m),d*T.beat*0.92),b,0.1,1.0)
            T.add(bell(mtof(m),d*T.beat),b,-0.2,0.3)
        b+=d
    T.buf[:,0]+=waves(T.L,0.5); T.buf[:,1]+=waves(T.L,0.5)
    write('music_victory',reverb(T.buf,2.4,0.3))

# ================= OUT TO THE ISLANDS =================
def isle():
    T=Track(118,32,3)
    prog=[('D3','M'),('D3','M'),('G3','M'),('A2','M'),('B2','m'),('G3','M'),('E3','m'),('A2','sus'),
          ('D3','M'),('F#3','m'),('G3','M'),('D3','M'),('E3','m'),('G3','M'),('A2','M'),('D3','M')]
    mel=parse_mel("F#5:1 A5:1 D6:1 | C#6:1.5 B5:0.5 A5:1 | B5:1 G5:1 B5:1 | A5:3 | D5:1 F#5:1 B5:1 | A5:1.5 G5:0.5 F#5:1 | G5:1 E5:1 B4:1 | C#5:2 E5:1 |"
                  " F#5:1 A5:1 D6:1 | E6:1.5 D6:0.5 C#6:1 | D6:1 B5:1 G5:1 | F#5:3 | G5:1 B5:1 E5:1 | D5:1.5 E5:0.5 G5:1 | F#5:1 E5:1 C#5:1 | D5:3")
    under=parse_mel("A4:3 | A4:3 | B4:3 | C#5:3 | D5:3 | B4:3 | B4:3 | A4:3 | A4:3 | C#5:3 | B4:3 | A4:3 | G4:3 | B4:3 | A4:3 | F#4:3")
    for rep in range(2):
        b0=rep*48
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k); b=b0+i*3
            T.add(bass(mtof(n(r)-12),1.4*T.beat),b,0,0.75)
            arp=[notes[0]+12,notes[1]+12,notes[2]+12,notes[0]+24,notes[2]+12,notes[1]+12]
            for j,a in enumerate(arp):
                T.add(pluck(mtof(a),0.4*T.beat,0.7,0.9),b+j*0.5,-0.45+0.12*j,0.42 if j else 0.55)
            T.add(timp(82,0.35),b,0.1,0.6)
            for j in (1,2,2.5):
                T.add(shaker(0.9 if j<2.2 else 0.5),b+j,0.5)
            if rep==1:
                T.add(pad([mtof(x+12) for x in notes],3*T.beat,cut=2000,att=0.35),b,0,0.6)
        b=b0
        for m,d in mel:
            if m is not None:
                if rep==0:
                    T.add(flute(mtof(m),d*T.beat*0.9,5.2),b,0.2,0.85)
                else:
                    T.add(pluck(mtof(m),d*T.beat,1.1,1.5),b,0.2,0.85)
                    T.add(bell(mtof(m+12),d*T.beat),b,-0.25,0.16)
            b+=d
        if rep==1:
            b=b0
            for m,d in under:
                T.add(flute(mtof(m),d*T.beat*0.95,4.6),b,-0.3,0.5)
                b+=d
    T.buf[:,0]+=waves(T.L,0.7); T.buf[:,1]+=waves(T.L,0.7)
    write('music_isle',reverb(T.buf,2.0,0.24),loud=-17.0,q='4')

# ================= WHERE THE LIGHT HAS GONE OUT =================
def dark():
    T=Track(74,16,4)
    prog=[('D2','m'),('D2','m'),('Eb2','M'),('D2','m'),('Bb1','M'),('G2','m'),('A1','M'),('A1','M'),
          ('D2','m'),('D2','m'),('Eb2','M'),('C2','m'),('Bb1','M'),('G2','m'),('A1','M'),('D2','m')]
    mel=parse_mel("r:2 A4:2 | Bb4:3 A4:1 | G4:4 | r:4 | r:2 D5:2 | C#5:1 D5:1 Bb4:2 | A4:4 | r:4 |"
                  " r:2 F5:2 | E5:3 D5:1 | Bb4:4 | r:2 C5:1 Eb5:1 | D5:4 | Bb4:2 G4:2 | A4:3 C#5:1 | D5:4")
    drops=np.random.default_rng(4)
    for i,(r,k) in enumerate(prog):
        root=n(r); notes=chord_notes(root,k)
        T.add(strings(mtof(root+12),4*T.beat,480),i*4,-0.2,1.1)
        T.add(strings(mtof(root+19),4*T.beat,520),i*4,0.25,0.7)
        T.add(pad([mtof(x+24) for x in notes],4*T.beat,cut=650,att=1.4),i*4,0,0.8)
        if i%2==0:
            T.add(timp(58,0.7),i*4,0,0.8)
            T.add(timp(58,0.45),i*4+0.6,0,0.7)
        for j in range(3):
            if drops.random()<0.62:
                m=notes[drops.integers(0,3)]+[36,48][drops.integers(0,2)]
                at=i*4+[0.5,1.5,2.0,2.75,3.5][drops.integers(0,5)]
                p=drops.uniform(-0.7,0.7)
                T.add(bell(mtof(m),0.5),at,p,0.16)
                T.add(bell(mtof(m),0.5),at+0.75,-p,0.07)
        T.add(pluck(mtof(notes[2]+12),1.0,0.4,1.6),i*4+2,0.3,0.4)
    b=0
    for m,d in mel:
        if m is not None: T.add(flute(mtof(m),d*T.beat*0.96,4.2),b,0.1,0.62)
        b+=d
    T.buf[:,0]+=waves(T.L,1.1); T.buf[:,1]+=waves(T.L,1.1)
    write('music_dark',reverb(T.buf,3.2,0.38),loud=-21.0,q='4')

# ================= FORTY FEET DOWN =================
def glass(f,dur):
    L=int((dur+1.6)*SR); t=np.arange(L)/SR
    v=1+0.003*np.sin(2*np.pi*3.6*t)*np.minimum(1,t/1.2)
    ph=np.cumsum(2*np.pi*f*v/SR)
    y=np.sin(ph)+0.12*np.sin(2*ph)+0.05*np.sin(3.01*ph)
    return y*env_adsr(L,0.7,0.4,0.8,1.5,int(dur*SR))*0.16

def whale(pts,dur):
    """a long call that slides from pitch to pitch"""
    L=int((dur+0.6)*SR); t=np.arange(L)/SR
    k=np.linspace(0,dur,len(pts)); f=np.exp(np.interp(t,k,np.log(pts)))
    b,a=signal.butter(1,3.0/(SR/2)); f=signal.filtfilt(b,a,f)
    f=f*(1+0.012*np.sin(2*np.pi*4.3*t)*np.minimum(1,t/1.0))
    ph=np.cumsum(2*np.pi*f/SR)
    y=np.sin(ph)+0.35*np.sin(2*ph)+0.12*np.sin(3*ph)
    return y*np.sin(np.pi*np.minimum(1,t/(dur+0.5)))**1.3*0.16

def under():
    T=Track(60,16,4)
    prog=[('D3','M7'),('A2','M'),('B2','m7'),('G2','M7'),('E3','m7'),('F#2','m'),('G2','M7'),('A2','sus')]
    mel=parse_mel("F#5:4 | A5:3 G5:1 | E5:4 | r:4 | D5:3 F#5:1 | B5:4 | A5:2 F#5:2 | r:4 | G5:4 | F#5:1 E5:3 | C#5:4 | r:4 | D5:2 E5:2 | F#5:4 | E5:4 | r:4")
    drops=np.random.default_rng(9)
    for i,(r,k) in enumerate(prog):
        root=n(r); notes=chord_notes(root,k); b=i*8
        T.add(pad([mtof(x+12) for x in notes],8*T.beat,cut=900,att=2.6,rel=3.0),b,-0.15,1.0)
        T.add(pad([mtof(x) for x in notes[:3]],8*T.beat,cut=520,att=2.2,rel=3.0),b,0.15,0.9)
        low=root-12 if root-12>=n('E1') else root
        L=int(8.5*SR); t=np.arange(L)/SR
        T.add(np.sin(2*np.pi*mtof(low)*t)*env_adsr(L,1.6,0.5,0.8,2.0,int(6.4*SR))*0.22,b)
        scale=[n(x) for x in ('D6','E6','F#6','A6','B6','D5','F#5','A5')]
        for j in range(9):
            if drops.random()<0.6:
                m=scale[drops.integers(0,len(scale))]; at=b+drops.integers(0,16)*0.5; p=drops.uniform(-0.8,0.8)
                T.add(bell(mtof(m),0.4),at,p,0.11)
                T.add(bell(mtof(m),0.4),at+1.5,-p*0.7,0.05)
    b=0
    for m,d in mel:
        if m is not None: T.add(glass(mtof(m),d*T.beat*0.97),b,0.1,0.8)
        b+=d
    for at,pts,p in ((13,(196,294,262,220),-0.6),(30,(247,330,494,370),0.5),(45,(165,220,196,147),-0.3),(60,(294,392,330),0.6)):
        T.add(whale(pts,3.4),at,p,0.55)
    nz=rng.standard_normal((T.L,2)); bb,aa=signal.butter(2,[60/(SR/2),420/(SR/2)],'band')
    sw=0.55+0.45*np.sin(2*np.pi*np.arange(T.L)/SR*5/(T.L/SR))
    T.buf+=signal.lfilter(bb,aa,nz,axis=0)*sw[:,None]*0.045
    write('music_under',reverb(T.buf,4.5,0.5),loud=-21.5,q='4')

# ================= THE LATER NIGHTS =================
def horn(f,dur):
    L=int((dur+0.35)*SR); t=np.arange(L)/SR
    v=1+0.0025*np.sin(2*np.pi*5.0*t)*np.minimum(1,t/0.5)
    ph=np.cumsum(2*np.pi*f*v/SR)
    a=np.minimum(1,t/0.09)
    y=sum(np.sin(h*ph)*(0.9**h)/h**0.8*a**(0.4*h) for h in range(1,8))
    bb,aa=signal.butter(2,1500/(SR/2)); y=signal.lfilter(bb,aa,y)
    return y*env_adsr(L,0.05,0.2,0.75,0.3,int(dur*SR))*0.15

def night2():
    T=Track(138,48,3)
    prog=[('E2','m'),('E2','m'),('C2','M'),('D2','M'),('E2','m'),('G2','M'),('A2','m'),('B1','M'),
          ('E2','m'),('E2','m'),('C2','M'),('D2','M'),('A2','m'),('C2','M'),('B1','M'),('B1','M')]
    mel=parse_mel("B3:2 E4:1 | G4:2 F#4:1 | E4:2 D4:1 | F#4:3 | G4:2 A4:1 | B4:2 A4:1 | C5:2 A4:1 | B4:3 |"
                  " E5:2 D5:1 | B4:2 G4:1 | A4:2 G4:1 | F#4:2 D4:1 | E4:2 C5:1 | B4:2 A4:1 | G4:1 F#4:1 D#4:1 | F#4:3")
    for rep in range(3):
        calm=rep==1
        for i,(r,k) in enumerate(prog):
            root=n(r); notes=chord_notes(root,k); b=rep*48+i*3
            T.add(strings(mtof(root+12),3*T.beat,850),b,-0.3,0.9 if not calm else 0.5)
            T.add(pad([mtof(x+24) for x in notes],3*T.beat,cut=950 if not calm else 1300,att=0.5),b,0,0.65)
            if not calm:
                for j,x in enumerate((0,2,1,2,0,2)):
                    T.add(strings(mtof(notes[x]+24),0.36*T.beat,1700),b+j*0.5,0.35,0.55 if j else 0.8)
                for j in range(3):
                    T.add(bass(mtof(root),0.5*T.beat,True),b+j,0,0.8 if j==0 else 0.5)
                T.add(timp(mtof(root+12) if mtof(root+12)>55 else 62,0.9),b,0,0.85)
                T.add(kick(0.5),b+2,0)
                for j in (1,2,2.5): T.add(hat(0.8 if j<2.2 else 0.45),b+j,0.4)
            else:
                for j,x in enumerate((0,1,2,0,2,1)):
                    T.add(pluck(mtof(notes[x]+24+(12 if j==3 else 0)),0.4*T.beat,0.6,1.0),b+j*0.5,-0.4+0.15*j,0.5)
                T.add(bass(mtof(root),2.6*T.beat),b,0,0.6)
                if i%4==0: T.add(timp(60,0.5),b,0,0.6)
        b=rep*48
        for m,d in mel:
            if calm: T.add(flute(mtof(m+12),d*T.beat*0.93,5.0),b,0.15,0.7)
            else:
                T.add(horn(mtof(m),d*T.beat*0.93),b,0.1,1.25)
                if rep==2: T.add(strings(mtof(m+12),d*T.beat*0.95,2000),b,-0.15,0.8)
            b+=d
    write('music_night2',reverb(T.buf,2.4,0.26),loud=-17.0,q='4')

# ================= WHAT COMES LAST, LATER ON =================
def boss2():
    T=Track(92,24,4)
    prog=[('D2','m'),('D2','m'),('Bb1','M'),('Bb1','M'),('G2','m'),('G2','m'),('A1','M'),('A1','M')]*3
    mel=parse_mel("D3:3 A3:1 | F3:2 E3:1 D3:1 | Bb3:3 A3:1 | F3:4 | G3:2 Bb3:2 | D4:3 C4:1 | C#4:2 E4:2 | A3:4 |"
                  " D4:3 A4:1 | F4:2 E4:1 D4:1 | Bb4:3 A4:1 | F4:4 | G4:2 Bb4:2 | D5:3 C5:1 | C#5:2 E5:2 | A4:4 |"
                  " F4:2 E4:2 | D4:4 | D4:2 C4:2 | Bb3:4 | Bb3:2 A3:2 | G3:2 Bb3:2 | A3:2 C#4:2 | D4:4")
    for i,(r,k) in enumerate(prog):
        root=n(r); notes=chord_notes(root,k); b=i*4; part=i//8
        T.add(strings(mtof(root+12),4*T.beat,800),b,-0.3,1.1)
        T.add(strings(mtof(root+19),4*T.beat,900),b,0.3,0.7)
        # voices, or something like them, a long way off
        T.add(pad([mtof(x+24) for x in notes]+[mtof(notes[0]+36)],4*T.beat,cut=1200+300*part,att=0.8),b,0,0.8+0.15*part)
        T.add(timp(58,1.1),b,0,1.0); T.add(timp(64,0.8),b+2,0,0.8); T.add(timp(58,0.6),b+3.5,0,0.7)
        T.add(kick(0.8),b,0); T.add(kick(0.6),b+2.5,0)
        for j in range(8):
            T.add(bass(mtof(root),0.42*T.beat,True),b+j*0.5,0,0.75 if j%4==0 else 0.5)
            if part>0: T.add(strings(mtof(notes[(0,1,2,1)[j%4]]+24),0.4*T.beat,1500),b+j*0.5,0.4,0.55)
        if i%2==1: T.add(bell(mtof(n('D4')),2.0),b,0.2,0.4)
    b=0
    for q,(m,d) in enumerate(mel):
        T.add(horn(mtof(m),d*T.beat*0.95),b,0.0,1.4)
        if b>=32: T.add(strings(mtof(m+12),d*T.beat*0.95,1800),b,-0.2,0.9)
        b+=d
    write('music_boss2',reverb(T.buf,3.0,0.32),loud=-18.0,q='4')

# ================= CHAPTERS 5 AND 6: PIPES, AND A MUSIC BOX =================
def organ(f,dur,stops=(0.5,1.0,0.55,0.7,0.32,0.28,0.14),soft=1.0):
    """a rank of pipes: the note, the octave below, the fifth above that, and the thin ones on top"""
    L=int((dur+0.45)*SR); t=np.arange(L)/SR
    y=np.zeros(L)
    for r,a in zip((0.5,1,1.5,2,3,4,6),stops):
        if f*r<7000: y+=a*np.sin(2*np.pi*f*r*(1+0.0009*np.sin(r*7))*t+r)
    chiff=rng.standard_normal(L)*np.exp(-t*38)*0.35
    bb,aa=signal.butter(2,[min(0.9,f*1.5/(SR/2)),min(0.95,f*5/(SR/2))],'band')
    y=y+signal.lfilter(bb,aa,chiff)
    y*=1+0.02*np.sin(2*np.pi*5.6*t)
    return y*env_adsr(L,0.035,0.08,0.88,0.32,int(dur*SR))*0.10*soft

def box(f,dur=0.3):
    """one tooth of a music box"""
    L=int((dur+1.7)*SR); t=np.arange(L)/SR
    y=np.sin(2*np.pi*f*t)*np.exp(-t*3.0)+0.38*np.sin(2*np.pi*f*3.01*t)*np.exp(-t*6.5)+0.16*np.sin(2*np.pi*f*6.2*t)*np.exp(-t*14)
    return y*np.minimum(1,t/0.0015)*0.22

def night3():
    T=Track(126,48,3)
    prog=[('D2','m'),('A1','M'),('D2','m'),('Bb1','M'),('G2','m'),('D2','m'),('E2','m'),('A1','M'),
          ('D2','m'),('F2','M'),('C2','M'),('G2','m'),('Bb1','M'),('G2','m'),('A1','M'),('D2','m')]
    mel=parse_mel("D4:1 E4:1 F4:1 | E4:2 C#4:1 | D4:1 F4:1 A4:1 | Bb4:2 A4:1 | G4:1 Bb4:1 D5:1 | A4:2 F4:1 | G4:1 F4:1 E4:1 | C#4:3 |"
                  " F4:1 A4:1 D5:1 | C5:2 A4:1 | G4:1 E4:1 C5:1 | Bb4:2 G4:1 | D5:1 Bb4:1 F4:1 | G4:1 A4:1 Bb4:1 | A4:1 G4:1 E4:1 | D4:3")
    for rep in range(3):
        alone=rep==1
        for i,(r,k) in enumerate(prog):
            root=n(r); notes=chord_notes(root,k); b=rep*48+i*3
            if not alone:
                # the left hand: one low, two high, like a roundabout that has gone wrong
                T.add(organ(mtof(root+12),0.8*T.beat,soft=1.25),b,-0.1,1.0)
                for j in (1,2):
                    for x in notes: T.add(organ(mtof(x+24),0.35*T.beat,(0.1,1.0,0.1,0.5,0.1,0.2,0.05)),b+j,0.25,0.5)
                T.add(bass(mtof(root),0.8*T.beat,True),b,0,0.8)
                T.add(timp(60,0.9),b,0,0.7)
                for j in (1,2): T.add(shaker(0.7),b+j,0.4,0.8)
                if rep==2:
                    T.add(strings(mtof(root+24),3*T.beat,1100),b,-0.35,0.7)
                    for j in range(6): T.add(strings(mtof(notes[(0,1,2,1,2,1)[j]]+24),0.38*T.beat,1500),b+j*0.5,0.4,0.42)
                    T.add(kick(0.55),b,0)
            else:
                T.add(pad([mtof(x+24) for x in notes],3*T.beat,cut=800,att=0.7),b,0,0.7)
                T.add(bass(mtof(root),2.6*T.beat),b,0,0.45)
                if i%4==3: T.add(bell(mtof(n('A3')),2.0),b,0.3,0.3)
        b=rep*48
        for m,d in mel:
            if alone:
                # nobody at the organ: only the box, running down
                T.add(box(mtof(m+24)),b,0.2,1.0); T.add(box(mtof(m+12)),b+0.5*d,-0.3,0.35)
            else:
                T.add(organ(mtof(m+12),d*T.beat*0.9,(0.35,1.0,0.3,0.8,0.4,0.4,0.2)),b,0.05,1.5)
                T.add(box(mtof(m+24)),b,0.35,0.5)
                if rep==2: T.add(horn(mtof(m),d*T.beat*0.93),b,-0.1,1.0)
            b+=d
    write('music_night3',reverb(T.buf,3.0,0.30),loud=-17.5,q='4')

def boss3():
    T=Track(132,32,4)
    prog=[('D2','m'),('D2','m'),('Eb2','M'),('D2','m'),('G2','m'),('Bb1','M'),('A1','M'),('A1','M'),
          ('D2','m'),('F2','M'),('Eb2','M'),('Bb1','M'),('G2','m'),('E2','m'),('A1','M'),('D2','m')]*2
    mel=parse_mel("D4:3 Eb4:1 | D4:2 A3:2 | G4:3 F4:1 | F4:4 | Bb4:3 A4:1 | F4:2 D4:2 | E4:2 G4:2 | C#5:4 |"
                  " D5:3 A4:1 | C5:2 A4:2 | Bb4:3 G4:1 | F4:4 | G4:2 Bb4:2 | G4:2 E4:2 | C#4:2 E4:2 | D4:4")
    for i,(r,k) in enumerate(prog):
        root=n(r); notes=chord_notes(root,k); b=i*4; full=i>=16
        for x in [root+12]+[q+24 for q in notes]: T.add(organ(mtof(x),3.8*T.beat,soft=0.9),b,0.0,0.75 if not full else 1.0)
        T.add(strings(mtof(root+12),4*T.beat,900),b,-0.3,1.0)
        # three, three and two
        for at in (0,1.5,3.0):
            T.add(timp(58 if at==0 else 66,1.1),b+at,0,1.0); T.add(kick(0.8),b+at,0)
        for j in range(8):
            T.add(bass(mtof(root),0.42*T.beat,True),b+j*0.5,0,0.8 if j in (0,3,6) else 0.45)
            T.add(hat(0.55 if j%2 else 0.3),b+j*0.5,0.45)
            T.add(strings(mtof(notes[(0,1,2,0,1,2,0,2)[j]]+24),0.4*T.beat,1600),b+j*0.5,0.4,0.5)
        if full:
            for j in range(16): T.add(box(mtof(notes[(0,2,1,2)[j%4]]+48),0.1),b+j*0.25,-0.5+j/16,0.22)
        if i%4==3: T.add(bell(mtof(n('D3')),3.0),b+2,0.2,0.8)
    for rep in range(2):
        b=rep*64
        for m,d in mel:
            T.add(horn(mtof(m),d*T.beat*0.95),b,0.0,1.5)
            T.add(organ(mtof(m+12),d*T.beat*0.95,(0.3,1.0,0.3,0.8,0.5,0.5,0.3)),b,0.15,1.2 if rep else 0.8)
            if rep: T.add(strings(mtof(m+12),d*T.beat*0.95,2000),b,-0.2,0.9)
            b+=d
    write('music_boss3',reverb(T.buf,3.4,0.32),loud=-17.5,q='4')

def serpent():
    """the first lighthouse there ever was: slow, and very big, and sorry"""
    T=Track(72,32,3)
    prog=[('D2','m'),('Bb1','M'),('F2','M'),('C2','M'),('G2','m'),('D2','m'),('Bb1','M'),('A1','M')]
    mel=parse_mel("A3:2 D4:1 | F4:3 | C4:2 F4:1 | E4:3 | D4:2 G4:1 | F4:2 E4:1 | D4:3 | C#4:3 |"
                  " A4:2 D5:1 | F5:3 | C5:2 A4:1 | G4:3 | Bb4:2 G4:1 | A4:2 F4:1 | G4:1 F4:1 E4:1 | A4:3")
    for rep in range(2):
        for i in range(16):
            r,k=prog[i%8]; root=n(r); notes=chord_notes(root,k); b=rep*48+i*3
            T.add(strings(mtof(root+12),3*T.beat,700),b,-0.25,1.0); T.add(strings(mtof(root+19),3*T.beat,800),b,0.25,0.7)
            T.add(pad([mtof(x+24) for x in notes]+[mtof(notes[0]+36)],3*T.beat,cut=1100+500*rep,att=1.0,rel=1.8),b,0,0.95)
            T.add(timp(55,1.0),b,0,0.9)
            if rep or i>=8:
                T.add(timp(62,0.6),b+2,0,0.6); T.add(kick(0.5),b,0)
                for j in range(6): T.add(pluck(mtof(notes[(0,1,2,1,2,1)[j]]+24),0.4*T.beat,0.5,1.3),b+j*0.5,-0.4+0.16*j,0.42)
            if rep: T.add(bass(mtof(root),2.7*T.beat),b,0,0.6)
        b=rep*48
        for m,d in mel:
            T.add(horn(mtof(m),d*T.beat*0.96),b,0.0,1.5)
            if rep: T.add(strings(mtof(m+12),d*T.beat*0.97,1900),b,-0.15,1.0)
            b+=d
    for at,pts,p in ((22,(147,220,196,165),-0.5),(46,(220,349,294,262),0.5),(70,(165,196,147,110),-0.3),(93,(196,294,392,349),0.4)):
        T.add(whale(pts,3.6),at,p,0.95)
    write('music_serpent',reverb(T.buf,4.2,0.42),loud=-18.0,q='4')

# ================= THE ISLANDS, EACH WITH ITS OWN =================
def breath(L,lo,hi,secs,level):
    """wind: noise that swells and dies, without a seam"""
    y=rng.standard_normal(L); b,a=signal.butter(2,[lo/(SR/2),hi/(SR/2)],'band'); y=signal.lfilter(b,a,y)
    t=np.arange(L)/SR; period=L/SR/max(1,round(L/SR/secs))
    return y*(0.35+0.65*np.sin(np.pi*t/period)**2)*0.05*level

def fair():
    """the Pearl Theatre and the Salvage Yard: a waltz for a small stage and a barrel organ"""
    T=Track(150,48,3)
    prog=[('F2','M'),('F2','M'),('C2','M'),('C2','M'),('C2','M'),('C2','M'),('F2','M'),('F2','M'),
          ('F2','M'),('D2','m'),('Bb1','M'),('Bb1','M'),('F2','M'),('C2','M'),('F2','M'),('F2','M')]
    mel=parse_mel("C5:1 F5:1 A5:1 | C6:2 A5:1 | G5:1 E5:1 C5:1 | Bb5:2 G5:1 | E5:1 G5:1 Bb5:1 | G5:1 F5:1 E5:1 | F5:1 A5:1 C6:1 | A5:3 |"
                  " C5:1 F5:1 A5:1 | D6:2 A5:1 | Bb5:1 D6:1 F6:1 | D6:2 Bb5:1 | C6:1 A5:1 F5:1 | G5:1 A5:1 G5:0.5 E5:0.5 | F5:3 | r:3")
    low=parse_mel("A3:3 | F3:3 | E3:3 | G3:3 | Bb3:3 | G3:2 E3:1 | F3:3 | C4:3 | A3:3 | F3:3 | D3:3 | F3:3 | A3:3 | Bb3:2 G3:1 | A3:3 | F3:1 E3:1 D3:1")
    for rep in range(3):
        b0=rep*48
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k); b=b0+i*3
            T.add(bass(mtof(n(r)+(0 if i%2==0 else (7 if n(r)<n('C2') else -5))),0.8*T.beat,True),b,-0.05,1.0)
            for j in (1,2):
                for x in notes: T.add(pluck(mtof(x+24),0.25*T.beat,0.6,0.45),b+j,0.3,0.34)
                T.add(shaker(0.7),b+j,0.45,0.8)
            if rep: T.add(kick(0.35),b,0); T.add(hat(0.35),b+2.5,0.4)
            if rep==2:
                for j in range(6): T.add(box(mtof(notes[(0,1,2,1,2,1)[j]]+48),0.1),b+j*0.5,-0.5+0.16*j,0.20)
        b=b0
        for m,d in mel:
            if m is not None:
                if rep!=1: T.add(organ(mtof(m),d*T.beat*0.88,(0.4,1.0,0.3,0.7,0.3,0.4,0.2)),b,0.05,1.1)
                if rep==1: T.add(flute(mtof(m),d*T.beat*0.9,5.4),b,0.15,0.9)
                T.add(box(mtof(m+12)),b,0.35,0.42)
            b+=d
        if rep:
            b=b0
            for m,d in low:
                T.add(horn(mtof(m),d*T.beat*0.92),b,-0.3,0.8); b+=d
    write('music_fair',reverb(T.buf,1.8,0.22),loud=-17.5,q='3')

def orchard():
    """the Pear Tree and Heron Point: an old song, for a fire with not many people round it"""
    T=Track(104,48,3)
    prog=[('G2','M'),('C3','M'),('G2','M'),('D3','M'),('E3','m'),('C3','M'),('D3','M'),('D3','M'),
          ('G2','M'),('C3','M'),('G2','M'),('D3','M'),('E3','m'),('C3','M'),('D3','M'),('G2','M')]
    mel=parse_mel("D5:1.5 E5:0.5 G5:1 | E5:2 C5:1 | D5:1 G5:1 B5:1 | A5:3 | G5:1 E5:1 B4:1 | C5:1 E5:1 G5:1 | F#5:1.5 E5:0.5 D5:1 | A4:3 |"
                  " D5:1.5 E5:0.5 G5:1 | E5:1 G5:1 C6:1 | B5:1.5 A5:0.5 G5:1 | A5:2 F#5:1 | G5:1 B5:1 E5:1 | E5:1 D5:1 C5:1 | D5:1 F#5:1 A5:1 | G5:3")
    under=parse_mel("B4:3 | G4:3 | B4:3 | F#4:3 | G4:3 | G4:3 | A4:3 | F#4:3 | B4:3 | G4:3 | D5:3 | D5:3 | B4:3 | G4:3 | F#4:3 | B4:3")
    for rep in range(3):
        b0=rep*48
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k); b=b0+i*3
            T.add(bass(mtof(n(r)-12 if n(r)>n('B2') else n(r)),2.2*T.beat),b,0,0.62)
            for j,x in enumerate([notes[0]+12,notes[2]+12,notes[0]+24,notes[1]+24,notes[0]+24,notes[2]+12]):
                T.add(pluck(mtof(x),0.6*T.beat,0.55,1.5),b+j*0.5,-0.4+0.13*j,0.46 if j else 0.6)
            if rep: T.add(strings(mtof(notes[0]+12),3*T.beat,900),b,-0.35,0.55); T.add(strings(mtof(notes[1]+12),3*T.beat,900),b,0.3,0.42)
            if rep==2: T.add(timp(73,0.35),b,0.1,0.5); T.add(shaker(0.6),b+1,0.4); T.add(shaker(0.6),b+2,0.4)
        b=b0
        for m,d in mel:
            if rep==0: T.add(pluck(mtof(m),d*T.beat,1.0,1.9),b,0.15,0.95)
            else: T.add(flute(mtof(m),d*T.beat*0.93,4.8),b,0.15,0.9)
            if rep==2: T.add(pluck(mtof(m),d*T.beat,0.8,1.5),b,0.3,0.45)
            b+=d
        if rep==2:
            b=b0
            for m,d in under: T.add(flute(mtof(m),d*T.beat*0.95,4.4),b,-0.35,0.5); b+=d
    write('music_orchard',reverb(T.buf,2.4,0.28),loud=-18.0,q='3')

def moon():
    """the Moon Well: hardly a tune, more of a slow turning"""
    T=Track(58,16,4)
    prog=[('Eb2','M7'),('F2','M'),('Eb2','M7'),('G2','m7'),('Ab2','M7'),('Bb1','sus'),('C2','m7'),('Bb1','sus')]*2
    mel=parse_mel("r:1 Bb5:1 D6:2 | C6:3 A5:1 | Bb5:2 G5:2 | D5:4 | r:1 C6:1 Eb6:2 | F5:3 Eb5:1 | G5:4 | r:4 |"
                  " r:1 G5:1 Bb5:2 | A5:3 C6:1 | D6:2 Bb5:2 | F5:4 | r:1 Ab5:1 C6:2 | Bb5:3 F5:1 | Eb5:4 | r:4")
    for i,(r,k) in enumerate(prog):
        root=n(r); notes=chord_notes(root,k); b=i*4
        T.add(pad([mtof(x+24) for x in notes],4*T.beat,cut=1300,att=1.6,rel=2.4),b,0,1.0)
        T.add(strings(mtof(root+12),4*T.beat,420),b,-0.2,0.8)
        T.add(bass(mtof(root),3.4*T.beat),b,0,0.34)
        turn=[notes[0],notes[2],notes[1]+12,notes[-1]+12,notes[1]+12,notes[2]]
        for j in range(12):
            T.add(pluck(mtof(turn[j%6]+36),0.3,0.35,1.7),b+j/3,-0.6+1.2*((j*5)%12)/11,0.20+0.05*(j%3==0))
    b=0
    for m,d in mel:
        if m is not None:
            T.add(bell(mtof(m),d*T.beat),b,0.15,0.42); T.add(bell(mtof(m),0.4),b+0.75,-0.45,0.10)
            if b>=32: T.add(flute(mtof(m-12),d*T.beat*0.95,4.2),b,-0.1,0.55)
        b+=d
    T.buf[:,0]+=waves(T.L,0.5); T.buf[:,1]+=waves(T.L,0.5)
    write('music_moon',reverb(T.buf,4.6,0.42),loud=-19.0,q='3')

def north():
    """Stormhead, the Keepers' Stair and the Winter Station: a long way to the next house"""
    T=Track(82,32,4)
    prog=[('A2','m'),('F2','M'),('C3','M'),('G2','M'),('A2','m'),('F2','M'),('G2','M'),('G2','M'),
          ('D3','m'),('A2','m'),('F2','M'),('G2','M'),('A2','m'),('F2','M'),('G2','M'),('A2','m')]
    mel=parse_mel("E5:3 D5:1 | C5:4 | G5:3 E5:1 | D5:4 | C5:2 E5:2 | A5:3 G5:1 | B4:2 D5:2 | G5:4 |"
                  " F5:3 E5:1 | C5:2 E5:2 | A4:3 C5:1 | D5:4 | E5:3 D5:1 | C5:2 A4:2 | B4:3 G4:1 | A4:4")
    for rep in range(2):
        b0=rep*64
        for i,(r,k) in enumerate(prog):
            root=n(r); notes=chord_notes(root,k); b=b0+i*4
            T.add(strings(mtof(root),4*T.beat,600),b,-0.25,0.95); T.add(strings(mtof(root+7),4*T.beat,700),b,0.25,0.55)
            T.add(pad([mtof(x+12) for x in notes],4*T.beat,cut=900+500*rep,att=1.1,rel=1.8),b,0,0.7)
            for j,x in enumerate([notes[0]+12,notes[2]+12,notes[1]+24,notes[2]+24]):
                T.add(pluck(mtof(x),0.8*T.beat,0.5,2.0),b+j,-0.35+0.22*j,0.42)
            if i%4==0: T.add(bell(mtof(n('A5')),1.5),b,0.5,0.15); T.add(timp(55,0.5),b,0,0.6)
            if rep:
                for j in (0,2.5): T.add(timp(55,0.45),b+j,0.1,0.5)
        b=b0
        for m,d in mel:
            if rep==0: T.add(flute(mtof(m),d*T.beat*0.95,4.4),b,0.1,0.9)
            else:
                T.add(horn(mtof(m-12),d*T.beat*0.95),b,-0.15,1.0); T.add(flute(mtof(m),d*T.beat*0.95,4.4),b,0.25,0.62)
            b+=d
    T.buf[:,0]+=breath(T.L,300,1400,9.0,0.9); T.buf[:,1]+=breath(T.L,260,1200,11.0,0.9)
    write('music_north',reverb(T.buf,3.4,0.34),loud=-18.0,q='3')

def chapel():
    """the Abbey, the Sunken Garden and the Whale House: a plain hymn, heard from outside"""
    T=Track(68,32,4)
    prog=[('C3','M'),('F2','M'),('C3','M'),('G2','M'),('A2','m'),('F2','M'),('G2','M'),('C3','M'),
          ('F2','M'),('C3','M'),('D3','m'),('A2','m'),('F2','M'),('C3','M'),('G2','M'),('C3','M')]
    mel=parse_mel("E5:2 G5:2 | A5:3 G5:1 | E5:2 C5:2 | D5:4 | E5:2 A5:2 | C6:3 A5:1 | B5:2 G5:2 | G5:4 |"
                  " A5:2 C6:2 | G5:3 E5:1 | F5:2 A5:2 | E5:4 | F5:2 A5:2 | G5:2 E5:2 | D5:3 B4:1 | C5:4")
    alto=parse_mel("C5:4 | C5:4 | G4:4 | B4:4 | C5:4 | F5:4 | D5:4 | E5:4 | F5:4 | E5:2 C5:2 | D5:4 | C5:4 | C5:4 | C5:4 | G4:4 | E4:4")
    for rep in range(2):
        b0=rep*64
        for i,(r,k) in enumerate(prog):
            root=n(r); notes=chord_notes(root,k); b=b0+i*4
            for x in [root]+[q+12 for q in notes]: T.add(organ(mtof(x),3.9*T.beat,(0.5,1.0,0.15,0.25,0.05,0.1,0.02),soft=0.5),b,0,0.62)
            T.add(pad([mtof(x+24) for x in notes],4*T.beat,cut=1500,att=0.9,rel=1.6),b,0.1,0.6)
            if i%8==0: T.add(bell(mtof(n('C4')),3.5),b,-0.3,0.55); T.add(bell(mtof(n('G4')),2.5),b+2,0.3,0.28)
            if rep:
                for j in range(8): T.add(pluck(mtof([notes[0],notes[1],notes[2],notes[0]+12,notes[2],notes[1]+12,notes[0]+12,notes[2]][j]+24),0.5*T.beat,0.4,1.6),b+j*0.5,-0.5+j/7,0.24)
        b=b0
        for m,d in mel:
            T.add(organ(mtof(m),d*T.beat*0.97,(0.3,1.0,0.1,0.4,0.05,0.15,0.03),soft=0.6),b,0.1,0.95)
            if rep: T.add(flute(mtof(m),d*T.beat*0.95,4.6),b,0.3,0.6)
            b+=d
        b=b0
        for m,d in alto: T.add(strings(mtof(m),d*T.beat,1100),b,-0.3,0.75); b+=d
    write('music_chapel',reverb(T.buf,4.0,0.40),loud=-18.5,q='3')

def marsh():
    """the Mangrove Lookout: something in the reeds has rhythm"""
    T=Track(108,32,4)
    prog=[('E2','m'),('E2','m'),('G2','M'),('A2','M'),('E2','m'),('E2','m'),('B2','m'),('E2','m')]
    mel=parse_mel("E5:0.5 G5:0.5 A5:1 r:0.5 B5:0.5 A5:1 | G5:1 E5:1 r:2 | D5:0.5 G5:0.5 B5:1 r:0.5 D6:0.5 B5:1 | A5:1 E5:1 C#5:1 r:1 |"
                  " E5:0.5 G5:0.5 A5:1 r:0.5 B5:0.5 D6:1 | B5:1 G5:0.5 E5:0.5 r:2 | F#5:1 D5:0.5 B4:0.5 r:0.5 D5:0.5 F#5:1 | E5:2 r:2")
    talk=parse_mel("r:4 | r:2 B4:0.5 D5:0.5 E5:1 | r:4 | r:2 E5:0.5 C#5:0.5 A4:1 | r:4 | r:2 G4:0.5 A4:0.5 B4:1 | r:4 | r:2 B4:0.5 G4:0.5 E4:1")
    for rep in range(4):
        b0=rep*32
        for i,(r,k) in enumerate(prog):
            root=n(r); notes=chord_notes(root,k); b=b0+i*4
            for at,g in ((0,1.0),(1.5,0.7),(2.5,0.8)): T.add(bass(mtof(root),0.5*T.beat,True),b+at,0,0.95*g)
            for j in range(8):
                T.add(shaker(0.95 if j%2 else 0.55),b+j*0.5,0.45,0.9)
                T.add(pluck(mtof(notes[(0,2,1,2,0,2,1,2)[j]]+24),0.12*T.beat,0.3,0.32),b+j*0.5,-0.5+0.1*j,0.55 if j in (0,3,6) else 0.32)
            T.add(timp(70,0.6),b,0,0.7); T.add(timp(92,0.4),b+2.5,0.2,0.6)
            if rep%2: T.add(pad([mtof(x+24) for x in notes],4*T.beat,cut=1000,att=0.8),b,0,0.5)
        b=b0
        if rep!=2:
            for m,d in mel:
                if m is not None: T.add(pluck(mtof(m),d*T.beat*0.6,0.9,0.8),b,0.2,1.05)
                b+=d
        b=b0
        if rep:
            for m,d in talk:
                if m is not None: T.add(flute(mtof(m),d*T.beat*0.9,6.0),b,-0.25,0.85)
                b+=d
    write('music_marsh',reverb(T.buf,1.8,0.22),loud=-18.0,q='3')

# ================= MORNINGS AT HOME =================
def day2():
    """a hornpipe for scrubbing steps to"""
    T=Track(108,32,4)
    prog=[('D3','M'),('G2','M'),('D3','M'),('A2','M'),('D3','M'),('G2','M'),('A2','M'),('D3','M'),
          ('G2','M'),('D3','M'),('E3','m'),('A2','M'),('D3','M'),('G2','M'),('A2','M'),('D3','M')]
    mel=parse_mel("F#5:1 A5:0.5 F#5:0.5 D5:1 E5:1 | G5:1.5 F#5:0.5 E5:1 D5:1 | F#5:1 A5:1 D6:1 A5:1 | E5:3 r:1 | F#5:1 A5:0.5 F#5:0.5 D5:1 E5:1 | G5:1 B5:1 A5:1 G5:1 | E5:1 F#5:0.5 G5:0.5 E5:1 C#5:1 | D5:3 r:1 |"
                  " B5:1.5 A5:0.5 G5:1 B5:1 | A5:1.5 G5:0.5 F#5:1 D5:1 | G5:1 F#5:0.5 E5:0.5 B4:1 E5:1 | C#5:2 E5:1 A5:1 | D6:1.5 C#6:0.5 A5:1 F#5:1 | G5:1 B5:1 D6:1 B5:1 | A5:1 G5:0.5 F#5:0.5 E5:1 C#5:1 | D5:3 r:1")
    for rep in range(2):
        b0=rep*64
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k); b=b0+i*4; low=n(r) if n(r)<n('C3') else n(r)-12
            T.add(bass(mtof(low),0.9*T.beat),b,0,0.8); T.add(bass(mtof(low+7),0.8*T.beat,True),b+2,0,0.6)
            for j in (1,3):
                for x in notes: T.add(pluck(mtof(x+12),0.25*T.beat,0.8,0.55),b+j,-0.3,0.30)
            for j in range(8): T.add(shaker((1.0,0.45,0.75,0.45)[j%4]),b+j*0.5,0.5)
            T.add(timp(82,0.3),b,0.1,0.6)
            if rep: T.add(pad([mtof(x+12) for x in notes],4*T.beat,cut=1900,att=0.3),b,0,0.5); T.add(kick(0.3),b+2,0)
        b=b0
        for m,d in mel:
            if m is not None:
                if rep==0: T.add(flute(mtof(m),d*T.beat*0.86,5.6),b,0.15,0.9)
                else: T.add(organ(mtof(m),d*T.beat*0.84,(0.1,1.0,0.1,0.6,0.1,0.3,0.1)),b,0.1,1.1)
                T.add(pluck(mtof(m),d*T.beat,0.9,1.0),b,0.3,0.5 if rep else 0.35)
            b+=d
    T.buf[:,0]+=waves(T.L,0.6); T.buf[:,1]+=waves(T.L,0.6)
    write('music_day2',reverb(T.buf,1.8,0.20),loud=-17.0,q='4')

def day3():
    """washing on the line, wind in the west"""
    T=Track(96,32,3)
    prog=[('D3','m'),('C3','M'),('F2','M'),('C3','M'),('D3','m'),('Bb2','M'),('C3','M'),('D3','m'),
          ('F2','M'),('C3','M'),('D3','m'),('Bb2','M'),('F2','M'),('C3','M'),('Bb2','M'),('D3','m')]
    mel=parse_mel("A5:2 F5:0.5 G5:0.5 | G5:1.5 E5:0.5 C5:1 | F5:1 A5:1 C6:1 | G5:3 | A5:1.5 G5:0.5 F5:1 | D5:1 F5:1 Bb5:1 | G5:1 F5:1 E5:1 | D5:3 |"
                  " C6:2 A5:1 | G5:1 E5:1 G5:1 | F5:1 A5:1 D6:1 | D6:2 Bb5:1 | C6:1 A5:1 F5:1 | E5:1 G5:1 E5:1 | F5:1 D5:1 F5:1 | D5:3")
    for rep in range(2):
        b0=rep*48
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k); b=b0+i*3
            T.add(bass(mtof(n(r)-12 if n(r)>=n('Bb2') else n(r)),2.4*T.beat),b,0,0.62)
            for j,x in enumerate([notes[0]+12,notes[1]+12,notes[2]+12,notes[0]+24,notes[2]+12,notes[1]+12]):
                T.add(pluck(mtof(x),0.5*T.beat,0.6,1.3),b+j*0.5,-0.45+0.14*j,0.44 if j else 0.58)
            T.add(strings(mtof(notes[0]+12),3*T.beat,900),b,-0.3,0.40); T.add(strings(mtof(notes[2]+12),3*T.beat,900),b,0.3,0.32)
            if rep:
                for j in (1,2,2.5): T.add(shaker(0.8 if j<2.2 else 0.45),b+j,0.45)
        b=b0
        for m,d in mel:
            T.add(flute(mtof(m),d*T.beat*0.94,4.9),b,0.15,0.9)
            if rep: T.add(box(mtof(m+12)),b,-0.35,0.28); T.add(flute(mtof(m-12),d*T.beat*0.94,4.5),b,-0.2,0.35)
            b+=d
    T.buf[:,0]+=breath(T.L,350,1500,8.0,0.7); T.buf[:,1]+=breath(T.L,300,1300,10.0,0.7)
    write('music_day3',reverb(T.buf,2.4,0.27),loud=-17.5,q='4')

def day4():
    """a clear cold morning: you can see all the way to the edge"""
    T=Track(84,32,4)
    prog=[('A2','M'),('E2','M'),('F#2','m'),('D3','M'),('A2','M'),('E2','M'),('D3','M'),('A2','M'),
          ('D3','M'),('A2','M'),('B2','m'),('E2','M'),('A2','M'),('F#2','m'),('D3','M'),('E2','M')]
    mel=parse_mel("C#6:2 B5:1 A5:1 | B5:3 G#5:1 | A5:2 C#6:1 E6:1 | D6:3 A5:1 | C#6:2 A5:1 E5:1 | G#5:2 B5:2 | A5:2 F#5:1 D5:1 | E5:4 |"
                  " F#5:2 A5:1 D6:1 | C#6:3 A5:1 | B5:2 D6:1 F#5:1 | E5:4 | E6:2 C#6:1 A5:1 | C#6:2 A5:1 F#5:1 | A5:2 F#5:1 A5:1 | B5:4")
    for rep in range(2):
        b0=rep*64
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k); b=b0+i*4
            T.add(bass(mtof(n(r) if n(r)<n('C3') else n(r)-12),3.2*T.beat),b,0,0.52)
            T.add(pad([mtof(x+12) for x in notes],4*T.beat,cut=1700,att=0.8,rel=1.6),b,0,0.75)
            for j in range(8):
                T.add(pluck(mtof([notes[0],notes[2],notes[0]+12,notes[1]+12,notes[2]+12,notes[1]+12,notes[0]+12,notes[2]][j]+12),0.5*T.beat,0.55,1.5),b+j*0.5,-0.5+j/7,0.34)
            if rep:
                T.add(timp(73,0.35),b,0.1,0.6)
                for j in (1,2,3): T.add(shaker(0.55),b+j,0.4)
        b=b0
        for m,d in mel:
            if rep==0: T.add(bell(mtof(m),d*T.beat),b,0.2,0.50); T.add(pluck(mtof(m),d*T.beat,0.8,1.7),b,0.1,0.55)
            else: T.add(flute(mtof(m),d*T.beat*0.95,4.7),b,0.15,0.85); T.add(bell(mtof(m),d*T.beat),b,-0.25,0.20)
            b+=d
    T.buf[:,0]+=waves(T.L,0.5); T.buf[:,1]+=waves(T.L,0.5)
    write('music_day4',reverb(T.buf,3.0,0.32),loud=-17.5,q='4')

def day5():
    """everybody is home, and there is a great deal to do"""
    T=Track(138,48,3)
    prog=[('Bb2','M'),('F2','M'),('G2','m'),('Eb3','M'),('Bb2','M'),('F2','M'),('Eb3','M'),('F2','M'),
          ('G2','m'),('D3','m'),('Eb3','M'),('Bb2','M'),('C3','m'),('Eb3','M'),('F2','M'),('Bb2','M')]
    mel=parse_mel("D5:1 F5:1 Bb5:1 | A5:2 F5:1 | Bb5:1 A5:1 G5:1 | G5:2 Eb5:1 | F5:1 Bb5:1 D6:1 | C6:2 A5:1 | Bb5:1 G5:1 Eb5:1 | F5:3 |"
                  " G5:1 Bb5:1 D6:1 | D6:2 A5:1 | G5:1 Bb5:1 Eb6:1 | D6:2 Bb5:1 | C6:1 D6:1 Eb6:1 | Bb5:1 G5:1 Bb5:1 | A5:1 G5:1 F5:1 | Bb5:3")
    under=parse_mel("Bb3:3 | C4:3 | D4:3 | Bb3:3 | D4:3 | C4:3 | G3:3 | A3:3 | Bb3:3 | A3:3 | G3:3 | F3:3 | Eb4:3 | G3:3 | C4:3 | D4:3")
    for rep in range(3):
        b0=rep*48
        for i,(r,k) in enumerate(prog):
            notes=chord_notes(n(r),k); b=b0+i*3
            T.add(bass(mtof(n(r) if n(r)<n('Bb2') else n(r)-12),0.9*T.beat),b,0,0.78)
            for j in (1,2):
                for x in notes: T.add(pluck(mtof(x+12),0.25*T.beat,0.75,0.6),b+j,-0.3,0.30)
                T.add(shaker(0.8),b+j,0.5)
            T.add(timp(78,0.32),b,0.1,0.6)
            if rep: T.add(pad([mtof(x+12) for x in notes],3*T.beat,cut=2000,att=0.25),b,0,0.5)
            if rep==2:
                for j in range(6): T.add(pluck(mtof(notes[(0,1,2,1,2,1)[j]]+24),0.3*T.beat,0.6,0.7),b+j*0.5,0.4-0.12*j,0.26)
        b=b0
        for m,d in mel:
            if rep==0: T.add(pluck(mtof(m),d*T.beat,1.0,1.4),b,0.15,0.95); T.add(bell(mtof(m+12),d*T.beat),b,-0.2,0.14)
            else: T.add(flute(mtof(m),d*T.beat*0.92,5.3),b,0.15,0.9)
            if rep==2: T.add(strings(mtof(m),d*T.beat*0.95,2000),b,-0.2,0.55)
            b+=d
        if rep:
            b=b0
            for m,d in under: T.add(horn(mtof(m),d*T.beat*0.94),b,-0.3,0.62); b+=d
    T.buf[:,0]+=waves(T.L,0.5); T.buf[:,1]+=waves(T.L,0.5)
    write('music_day5',reverb(T.buf,2.0,0.23),loud=-17.0,q='4')

def night4():
    """chapter 2 after dark: people in boats, with fires"""
    T=Track(112,32,4)
    prog=[('D2','m'),('D2','m'),('Bb1','M'),('C2','M'),('D2','m'),('G2','m'),('A1','M'),('D2','m'),
          ('F2','M'),('C2','M'),('G2','m'),('A1','M'),('Bb1','M'),('C2','M'),('A1','M'),('A1','M')]
    mel=parse_mel("D4:1.5 A3:0.5 D4:1 E4:1 | F4:2 E4:1 D4:1 | D4:1.5 Bb3:0.5 D4:1 F4:1 | E4:3 C4:1 | F4:1.5 E4:0.5 D4:1 F4:1 | G4:2 Bb4:2 | A4:1 G4:1 E4:1 C#4:1 | D4:4 |"
                  " A4:2 F4:1 A4:1 | G4:2 E4:1 C4:1 | Bb4:2 G4:1 Bb4:1 | A4:3 E4:1 | D5:2 Bb4:1 F4:1 | E4:1 G4:1 C5:2 | C#5:2 A4:1 G4:1 | E4:4")
    for rep in range(2):
        b0=rep*64
        for i,(r,k) in enumerate(prog):
            root=n(r); notes=chord_notes(root,k); b=b0+i*4
            for at,g in ((0,1.0),(1.5,0.75),(3.0,0.85)): T.add(timp(62 if at==0 else 74,g),b+at,0,0.95); T.add(kick(0.5*g),b+at,0)
            for j in range(8):
                T.add(bass(mtof(root),0.42*T.beat,True),b+j*0.5,0,0.8 if j in (0,3,6) else 0.42)
                T.add(strings(mtof(notes[(0,2,1,0,2,1,0,1)[j]]+24),0.4*T.beat,1300),b+j*0.5,0.4,0.42)
                T.add(shaker(0.8 if j%2 else 0.4),b+j*0.5,-0.45)
            T.add(strings(mtof(root+12),4*T.beat,750),b,-0.3,0.9)
            if rep: T.add(pad([mtof(x+24) for x in notes],4*T.beat,cut=1100,att=0.5),b,0,0.65); T.add(hat(0.5),b+2,0.4)
        b=b0
        for m,d in mel:
            T.add(horn(mtof(m),d*T.beat*0.94),b,0.0,1.5)
            if rep: T.add(strings(mtof(m+12),d*T.beat*0.95,1900),b,-0.15,0.95)
            b+=d
    write('music_night4',reverb(T.buf,2.6,0.28),loud=-17.0,q='4')

ALL={'day2':day2,'day3':day3,'day4':day4,'day5':day5,'night4':night4,'fair':fair,'orchard':orchard,'moon':moon,'north':north,'chapel':chapel,'marsh':marsh,'title':title,'day':day,'night':night,'boss':lambda:night('music_boss',124,True),'victory':victory,'isle':isle,'dark':dark,'under':under,'night2':night2,'boss2':boss2,'night3':night3,'boss3':boss3,'serpent':serpent}
if __name__=='__main__':
    for k in sys.argv[1:] or ALL: ALL[k]()
