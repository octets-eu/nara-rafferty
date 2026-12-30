"""Sounds of the walkers, all computed, nothing recorded: the tongue of the little old men, stone, ropes. Usage: venv/bin/python island/make_sounds.py
Their tongue is invented: soft sounds, long vowels, no words of any language meant. A voice is a buzz through moving resonances, like a throat."""
import os, sys, math, wave, numpy as np; from scipy.signal import lfilter, butter, fftconvolve
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+'/../../game/base/sound/island'; os.makedirs(OUT, exist_ok=True); SR = 22050
V = dict(a=(730, 1090, 2440), e=(500, 1750, 2480), i=(300, 2200, 2950), o=(540, 860, 2410), u=(320, 800, 2240), y=(310, 1650, 2150), O=(470, 1300, 2000))
def speak(text, f0, size=1.1, speed=1., seed=1, shaky=1., breath=.10):
    """text: syllables with spaces between words, ' lifts the tone, , falls, : long"""
    r = np.random.default_rng(seed); seg = []; tone = 0.
    i = 0
    while i < len(text):
        c = text[i]; L = 1.
        while i+1 < len(text) and text[i+1] in ":',": L *= 2.1 if text[i+1] == ':' else 1; tone += .16 if text[i+1] == "'" else -.16 if text[i+1] == ',' else 0; i += 1
        if c in V: seg.append((c, .15*L/speed, V[c], 1., .0, tone))
        elif c in 'mn': seg.append((c, .10*L/speed, (270, 1000 if c == 'm' else 1450, 2200), .42, 0., tone))
        elif c in 'lrw': seg.append((c, .06*L/speed, dict(l=(360, 1250, 2700), r=(430, 1200, 1600), w=(310, 700, 2150))[c], .55 if c != 'r' else .3, 0., tone))
        elif c == 'h': seg.append((c, .09/speed, None, .30, 1., tone))
        elif c == 's': seg.append((c, .10/speed, (3200, 4600, 6200), .10, 1., tone))
        elif c in 'tkb': seg.append((c, .05/speed, None, .0, 0., tone)); seg.append((c, .02/speed, dict(t=(1800, 3200, 4200), k=(1100, 1900, 2900), b=(300, 800, 1800))[c], .35, 1., tone))
        elif c == ' ': seg.append((c, .16/speed, None, 0., 0., tone)); tone *= .5
        i += 1
    F = []; last = V['o']
    for k, (c, d, f, a, nz, tn) in enumerate(seg):
        nx = next((s[2] for s in seg[k:] if s[2]), last); f = f or nx; last = f; n = max(2, int(d*200)); F += [(*f, a, nz, tn)]*n
    F = np.array(F+[(*last, 0, 0, 0)]*20, float); ker = np.hanning(11); ker /= ker.sum(); G = np.stack([np.convolve(np.pad(F[:, j], 5, mode='edge'), ker, 'valid') for j in range(F.shape[1])], 1); hop = SR//200; n = len(G)*hop; t = np.arange(n)/SR; x = np.interp(np.arange(n)/hop, np.arange(len(G)), G[:, 5])
    drift = np.interp(t, np.linspace(0, t[-1], 9), r.normal(0, .025, 9)); f = f0*np.exp(x+drift+shaky*.028*np.sin(2*math.pi*5.3*t+r.uniform(0, 6))-.10*t/t[-1])*(1+shaky*.012*np.interp(t, np.linspace(0, t[-1], len(G)), r.normal(size=len(G)))); ph = np.cumsum(f)/SR; q = ph % 1; buzz = np.where(q < .62, np.sin(math.pi*q/.62)**2, 0); buzz = np.diff(buzz, prepend=0)*9; ns = r.normal(size=n)
    A = np.interp(np.arange(n)/hop, np.arange(len(G)), G[:, 3]); Z = np.interp(np.arange(n)/hop, np.arange(len(G)), np.clip(G[:, 4], 0, 1)); src = (buzz*(1-Z)+ns*.22*Z+ns*breath*np.clip(buzz, 0, 1))*A; out = np.zeros(n)
    for b, (bw, g) in enumerate(((75, 1.), (100, .55), (150, .28))):
        zi = np.zeros(2); y = np.zeros(n)
        for k in range(len(G)): fr = min(G[k, b]*size, SR*.45); R = math.exp(-math.pi*bw/SR); w = 2*math.pi*fr/SR; y[k*hop:(k+1)*hop], zi = lfilter([(1-R)*math.sqrt(1-2*R*math.cos(2*w)+R*R)], [1, -2*R*math.cos(w), R*R], src[k*hop:(k+1)*hop], zi=zi)
        out += g*y/max(1e-6, np.sqrt((y**2).mean()))
    e = np.minimum(1, np.minimum(np.arange(n), n-np.arange(n))/(SR*.02)); return out*e
def room(x, wet=.16, s=.5, seed=5): r = np.random.default_rng(seed); k = r.normal(size=int(SR*s))*np.exp(-np.arange(int(SR*s))/SR*9); b, a = butter(2, 2200/(SR/2)); k = lfilter(b, a, k); w = fftconvolve(np.pad(x, (0, len(k))), k)[:len(x)+len(k)]; return np.pad(x, (0, len(k)))+wet*w/max(1e-9, np.abs(w).max())*np.abs(x).max()
def save(x, name, peak=.8): x = x/np.abs(x).max()*peak; w = wave.open(OUT+'/'+name+'.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); w.close(); print(name, round(len(x)/SR, 2), 's')
def together(L): n = max(len(a)+o for a, o in L); y = np.zeros(n); [y.__setitem__(slice(o, o+len(a)), y[o:o+len(a)]+a) for a, o in L]; return y
CALL = ("o:'ra me:'nu,", "ho:'lu ta:,ra", "wo:' neme:,", "o:'ra solu:'e,"); ANSWER = ("hu:m, ra:", "hu:m, lo:", "ho:, mu:,", "hu:m, ra:"); TALK = ("ne tolu ma:' rane, somu", "hm:' wela no:ra,", "tei ta lumo:' hare,ne", "sora: mu ne'lu wa,"); PLEASE = ("ne: ne: rolu', me:na,", "ho: so'mu, tala me:,"); LAMENT = (("mo:, u:,", 98), ("mo:' o:, u:,", 123)); FEAR = ("ai'ja: ne' ne' ne'", "u'wa: la'ra la'ra"); THANKS = ("mo:ra sele:'nu, o:ra", "hu:'mela no:,ra")
if __name__ == '__main__':
    for i, w in enumerate(CALL): save(room(speak(w, 150, 1.12, .80, 10+i, 1.4)), 'call%d' % (i+1), .85)
    for i, w in enumerate(ANSWER): save(room(together([(speak(w, f, z, .78+.03*k, 40+i*7+k, 1.2), int(SR*o)) for k, (f, z, o) in enumerate(((112, 1.02, 0), (126, 1.10, .05), (141, 1.17, .02), (104, 1.05, .09)))])), 'answer%d' % (i+1), .75)
    for i, w in enumerate(TALK): save(room(speak(w, (132, 158, 120, 146)[i], 1.12, .95, 70+i, 1.5, .16)), 'talk%d' % (i+1), .6)
    for i, w in enumerate(PLEASE): save(room(speak(w, 146, 1.12, .85, 90+i, 1.3)), 'please%d' % (i+1), .75)
    for i, w in enumerate(FEAR): save(room(speak(w, 215, 1.15, 1.35, 95+i, 2.2, .2)), 'fear%d' % (i+1), .85)
    for i, w in enumerate(THANKS): save(room(together([(speak(w, f, z, .75, 98+i*5+k, 1.2), int(SR*o)) for k, (f, z, o) in enumerate(((118, 1.05, 0), (140, 1.12, .06), (104, 1.0, .11)))])), 'thanks%d' % (i+1), .75)
    for i, L in enumerate((((82, 0), (98, .1), (123, .2), (147, .3)), ((87, 0), (104, .1), (131, .25), (156, .35)))):          # they hum for the one who is gone
        save(room(together([(speak(("hu:m:, mo::, u::,", "mu::, o::' u::,,")[(i+k) % 2], f, 1.0+.05*k, .42, 300+i*9+k, .9, .2), int(SR*o)) for k, (f, o) in enumerate(L)]), .4, 1.1), 'lament%d' % (i+1), .6)
    q = np.arange(int(SR*4.2))/SR; rl = np.random.default_rng(12); y = np.zeros(len(q))          # he turns into light: glass and breath, rising
    for k in range(26): f = 523*2**(rl.choice([0, 4, 7, 11, 12, 16, 19, 24])/12); o = rl.uniform(.1, 2.6); y += np.sin(2*math.pi*f*(q-o)*(1+.004*k/26))*np.exp(-(q-o)*1.7)*(q > o)*np.clip((q-o)/.05, 0, 1)*rl.uniform(.2, .6)
    b = np.random.default_rng(4).normal(size=len(q)); b = lfilter(*butter(2, [900/(SR/2), 4200/(SR/2)], 'band'), b)*np.exp(-((q-1.1)/.8)**2); save(room(y+b*.8, .35, 1.2), 'light1', .55)
    r = np.random.default_rng(3); n = int(SR*1.3); t = np.arange(n)/SR; lp = lambda x, f: lfilter(*butter(2, f/(SR/2)), x); hp = lambda x, f: lfilter(*butter(2, f/(SR/2), 'high'), x)
    for i in range(3): b = np.sin(2*math.pi*np.cumsum(34+46*np.exp(-t*(16+3*i)))/SR)*np.exp(-t*6.5); g = np.zeros(n); [g.__setitem__(slice(k, k+400), g[k:k+400]+r.normal(size=400)*np.exp(-np.arange(400)/60)*r.uniform(.1, .5)*math.exp(-k/SR*4)) for k in r.integers(900, n-400, 60)]; save(b*1.0+lp(r.normal(size=n), 420+60*i)*np.exp(-t*20)*2.2+hp(lp(g, 3800), 700)*.35, 'thud%d' % (i+1), .95)
    q = np.arange(int(SR*2.4))/SR; bell = sum(a*np.sin(2*math.pi*f*(q-o))*np.exp(-(q-o)*d)*(q > o) for f, a, d, o in ((392, .6, 2.2, .12), (587.3, .5, 2.4, .30), (784, .45, 2.6, .48), (1174.7, .22, 3.2, .48), (988, .3, 2.8, .70))); page = hp(lp(r.normal(size=len(q)), 5200), 1300)*(np.exp(-((q-.08)/.05)**2)+.7*np.exp(-((q-.22)/.06)**2)); save(room(bell+page*.35, .3, .9), 'book', .6)
    n = int(SR*2.2); t = np.arange(n)/SR
    for i in range(2): m = np.interp(t, np.linspace(0, 2.2, 40), r.uniform(.15, 1, 40)); e = np.sin(math.pi*np.clip(t/2.2, 0, 1))**.7; save((hp(lp(r.normal(size=n), 900), 120)+.35*hp(lp(r.normal(size=n), 2800), 900))*m*e, 'scrape%d' % (i+1), .6)
    for i in range(3):
        n = int(SR*1.6); y = np.zeros(n); p = 0
        while p < n-900: d = np.exp(-np.arange(900)/110.); f = r.uniform(520, 640)*(1+.25*p/n); y[p:p+900] += d*np.sin(2*math.pi*f*np.arange(900)/SR)*r.uniform(.4, 1)+.5*d*np.sin(2*math.pi*f*2.7*np.arange(900)/SR); p += int(SR/r.uniform(26, 58))
        t = np.arange(n)/n; save(y*np.sin(math.pi*t)**.8, 'creak%d' % (i+1), .4)
