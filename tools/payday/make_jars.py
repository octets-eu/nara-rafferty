"""Sounds of breaking clay and the picture of the olives (code: dv_jars.cpp). All made here.
Usage: tools/venv/bin/python tools/payday/make_jars.py"""
import os, wave, numpy as np
from PIL import Image
from scipy import signal, ndimage as nd
B = os.path.dirname(os.path.abspath(__file__))+'/../../game/base'; SR = 22050; R = np.random.default_rng(12); T = lambda s: np.arange(int(s*SR))/SR
def put(x, name, peak): x = x/np.abs(x).max()*peak; f = wave.open(B+'/sound/pd/'+name+'.wav', 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((x*32767).astype('<i2').tobytes()); f.close()
def band(x, lo, hi): return signal.sosfilt(signal.butter(2, (lo, hi), 'band', fs=SR, output='sos'), x)
def ring(f0, d, L=.35):          # a piece of clay: a few tones that do not fit together and die quickly
    t = T(L); return sum(a*np.sin(2*np.pi*f0*m*R.uniform(.97, 1.03)*t+R.uniform(0, 6))*np.exp(-t*d*(1+.5*j)) for j, (m, a) in enumerate(((1, 1), (1.52, .75), (2.31, .55), (3.07, .35), (3.9, .2))))*np.minimum(t/.0006, 1)+.35*band(R.normal(size=len(t)), 1500, 8000)*np.exp(-t*420)
def crash(L, low, n, spread, body, tones):          # the crack, the hollow body, then the pieces
    o = np.zeros(int(L*SR)); t = T(L); o += 1.5*band(R.normal(size=len(t)), 700, 7500)*(np.exp(-t*75)+.16*np.exp(-t*13)); o += body*np.sin(2*np.pi*low*t*(1-.25*t))*np.exp(-t*26)+.6*body*np.sin(2*np.pi*low*2.35*t)*np.exp(-t*34)
    for k in range(n): at = R.exponential(spread) if k else 0; i = int(min(at, L-.1)*SR); s = ring(R.uniform(*tones), R.uniform(26, 60))*R.uniform(.2, .9)*np.exp(-at*2.4); j = min(len(o), i+len(s)); o[i:j] += s[:j-i]
    return o*np.minimum((L-t)/.08, 1)
for i in range(3): put(crash(1.5, R.uniform(150, 200), 46, .20, 1.7, (900, 3300)), 'jar%d' % (i+1), .85); put(crash(.9, R.uniform(330, 440), 20, .11, .6, (1700, 5200)), 'cup%d' % (i+1), .65); put(ring(R.uniform(1900, 3400), 34, .25), 'shard%d' % (i+1), .32)
L = 1.7; t = T(L); o = np.zeros(len(t))
for at in L*.85*R.beta(1.4, 3.2, 240): i = int(at*SR); q = T(.05); s = (np.sin(2*np.pi*R.uniform(260, 620)*q)*np.exp(-q*130)+.25*band(R.normal(size=len(q)), 400, 2500)*np.exp(-q*200))*R.uniform(.1, 1); j = min(len(o), i+len(s)); o[i:j] += s[:j-i]
put(o, 'olives', .5)
n = 128; Y, X = np.mgrid[0:n, 0:n]/(n-1)*2-1; pic = np.zeros((2*n, 2*n, 4))
for k, (c, sq) in enumerate((((.42, .46, .17), .80), ((.33, .37, .13), .74), ((.22, .15, .17), .82), ((.50, .49, .22), .77))):
    r = np.hypot(X, Y/sq); z = np.sqrt(np.clip(1-r**2, 0, 1)); l = np.clip(.38+.62*(.35*-X+.45*-Y+.82*z), .15, 1.2); g = nd.gaussian_filter(R.normal(size=(n, n)), 3); g /= g.std(); q = np.array(c)*(l*(1+.07*g))[..., None]*1.25+(np.clip(-.45*X-.5*Y+.74*z, 0, 1)**26*.35)[..., None]; q = np.where((np.hypot(X-.80, Y/.9) < .12)[..., None], np.array([.18, .13, .07]), q); pic[k//2*n:k//2*n+n, k % 2*n:k % 2*n+n] = np.dstack([q, np.clip((1-r)*18, 0, 1)])
Image.fromarray((np.clip(pic, 0, 1)*255).astype('uint8')).save(B+'/gfx/pd/olive.png')
