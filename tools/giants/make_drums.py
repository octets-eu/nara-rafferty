"""Slit drums for the ending: 16 seconds, slowly faster. Usage: venv/bin/python giants/make_drums.py out.wav"""
import numpy as np, wave, sys
r = np.random.default_rng(6); sr = 22050; n = sr*17; x = np.zeros(n+sr*3)
def hit(t, f, a, d=.32):
    k = int(t*sr); q = np.arange(int(sr*1.4))/sr; s = (np.sin(2*np.pi*f*q*(1+.05*np.exp(-q*30)))+.45*np.sin(2*np.pi*f*2.41*q)*np.exp(-q*9)+.25*np.sin(2*np.pi*f*4.2*q)*np.exp(-q*22))*np.exp(-q/d)+r.normal(size=len(q))*np.exp(-q*160)*.35; x[k:k+len(q)] += a*s
t = .2; i = 0
while t < 15.6:
    p = min(1, t/14); b = .50-.17*p
    hit(t, 74, .9); hit(t+b*.75, 98, .42+.2*p); hit(t+b*1.5, 98, .5)
    if i % 2 or p > .4: hit(t+b*1.75, 131, .36, .18)
    if p > .55: hit(t+b, 131, .34, .16); hit(t+b*.25, 165, .22, .12)
    t += b*2; i += 1
hit(15.7, 62, 1.4, .8); e = np.zeros_like(x)
for d, g in ((.031, .3), (.067, .22), (.113, .17), (.19, .12), (.31, .08)): k = int(d*sr); e[k:] += x[:-k]*g       # valley echo
x = np.tanh((x+e)*.8)*.8; x = x[:n]; w = wave.open(sys.argv[1], 'wb'); w.setparams((1, 2, sr, n, 'NONE', '')); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
