"""Rain and wind of the island, computed: sound/island/rain1, rain2, wind1, wind2 and the picture of a falling drop. Usage: venv/bin/python island/make_weather.py"""
import os, math, wave, numpy as np; from scipy.signal import lfilter, butter; from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE+'/../../game/base'; SR = 22050
def save(y, name, peak): y = y/np.abs(y).max()*peak; w = wave.open(B+'/sound/island/'+name+'.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close()
def band(x, lo, hi): return lfilter(*butter(2, [lo/(SR/2), hi/(SR/2)], 'band'), x)
def slow(r, n, k, lo, hi): return np.interp(np.arange(n), np.linspace(0, n, k), r.uniform(lo, hi, k))
r = np.random.default_rng(7)
for name, peak, low, drops in (('rain1', .16, .5, 500), ('rain2', .34, 1., 1500)):          # 6.5 s, one every 5 s: they overlap without a seam
    n = int(SR*6.5); t = np.arange(n)/SR; y = band(r.normal(size=n), 900, 7500)*.5+band(r.normal(size=n), 180, 900)*low*.6; y *= slow(r, n, 14, .85, 1.1)
    for k in r.integers(0, n-300, drops): y[k:k+300] += np.sin(2*math.pi*r.uniform(1100, 4200)*np.arange(300)/SR)*np.exp(-np.arange(300)/r.uniform(18, 60))*r.uniform(.1, .9)**2*1.6
    save(y*np.sqrt(np.clip(np.minimum(t, 6.5-t)/1.5, 0, 1)), name, peak)
for i, L in enumerate((8.5, 7.)):          # a gust: noise through a moving throat
    n = int(SR*L); t = np.arange(n)/SR; x = r.normal(size=n); env = np.sin(math.pi*t/L)**1.6*slow(r, n, 9, .6, 1.); f = 210+330*env+slow(r, n, 12, -40, 40); y = np.zeros(n); a = b = 0.
    for k in range(n): R = .985; c = 2*R*math.cos(2*math.pi*f[k]/SR); v = x[k]+c*a-R*R*b; b, a = a, v; y[k] = v
    save((y/np.abs(y).std()*.6+band(x, 90, 700)*1.4)*env, 'wind%d' % (i+1), .30)
w, h = 16, 128; yy, xx = np.mgrid[0:h, 0:w]; a = np.exp(-(((xx+.5)/w-.5)/.17)**2)*np.sin(math.pi*(yy+.5)/h)**.7; Image.fromarray((np.dstack([np.ones((h, w, 3)), a])*255).astype('uint8'), 'RGBA').save(B+'/textures/is/rain.png')
