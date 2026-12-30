"""The engines of the speeders, computed. Nara: sound/island/ride0 to ride5, from standing to turbo, the game fades from one to the next with her speed
(ES_Ride in dv_escape.cpp). The troopers: bike_near (comes closer) and bike_away (drives away, lower), loops of 2 s without a seam.
Another sound than the one of her own speeder: the game merges equal loops, hers would swallow theirs. Usage: venv/bin/python island/make_bikes.py"""
import os, math, wave, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+'/../../game/base/sound/island/'; SR = 22050; n = SR*2; t = np.arange(n)/SR
def save(y, name, peak): y = y/np.abs(y).max()*peak; w = wave.open(OUT+name+'.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
def noise(lo, hi, seed): s = np.fft.rfft(np.random.default_rng(seed).normal(size=n)); f = np.fft.rfftfreq(n, 1/SR); y = np.fft.irfft(s*np.exp(-((np.log(np.maximum(f, 1))-math.log(math.sqrt(lo*hi)))/(math.log(hi/lo)/2))**2), n); return y/y.std()
def engine(k):          # k: pitch. Every frequency fits a whole number of times into the 2 seconds
    q = lambda f: round(f*k*2)/2; f0 = q(88); warble = .55*np.sin(2*math.pi*9*t)
    growl = sum(np.sin(2*math.pi*f0*h*t+h*h*.7)/h**.8 for h in range(1, 15))*(1+.35*np.sin(2*math.pi*22*t))
    whine = sum(a*np.sin(2*math.pi*q(f)*t+warble*m) for f, a, m in ((930, 1., 3), (1395, .55, 4), (1860, .32, 6), (2790, .16, 8)))
    return growl/growl.std()*.55+whine/whine.std()*.62*(1+.25*np.sin(2*math.pi*9*t))+noise(900*k, 3600*k, 5)*.22
save(engine(1.12), 'bike_near', .80); save(engine(.84), 'bike_away', .72)

# hers: deep and smooth, two strings a fifth apart that beat slowly, a soft purr below, more air and a singing tone with the speed
def ride(i):
    u = i/5; k = (.62, .76, .92, 1.10, 1.30, 1.72)[i]; q = lambda f: round(f*k*2)/2; f0 = q(62)
    purr = sum(np.sin(2*math.pi*f0*h*t+h*1.3)/h**1.35 for h in range(1, 11))*(1+(.30-.2*u)*np.sin(2*math.pi*round(13*k)*t))
    s = sum(a*(np.sin(2*math.pi*q(f)*t)+.8*np.sin(2*math.pi*(q(f)+d)*t+1)) for f, a, d in ((186, 1., 1.5), (279, .75, 2), (372, .40, 2.5), (558, .10+.30*u, 3), (744, .04+.30*u*u, 4)))
    return purr/purr.std()*(.75-.25*u)+s/s.std()*(.38+.25*u)+noise(260*k, 1500*k, 9)*(.10+.22*u)
for i in range(6): y = ride(i); save(y/y.std(), 'ride%d' % i, .62+.04*i)
