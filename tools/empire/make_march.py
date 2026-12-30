"""The march: low drums at the pace of the steps and a mournful brass line, 38.4 seconds, loops. Usage: venv/bin/python empire/make_march.py out.wav"""
import numpy as np, wave, sys, os
from scipy.signal import butter, sosfilt
sr = 22050; B = .6; n = int(sr*B*64); x = np.zeros(n); r = np.random.default_rng(5)
def add(t, y): k = (int(t*sr)+np.arange(len(y))) % n; np.add.at(x, k, y)
def drum(t, f, a, d): q = np.arange(int(sr*1.5))/sr; add(t, a*(np.sin(2*np.pi*f*q*(1+.5*np.exp(-q*22)))*np.exp(-q/d)+.35*r.normal(size=len(q))*np.exp(-q*70)))
def snare(t, a): q = np.arange(int(sr*.25))/sr; add(t, a*sosfilt(butter(2, (900, 6000), 'band', fs=sr, output='sos'), r.normal(size=len(q)))*np.exp(-q*26))
def steps(t, a):
    for _ in range(26): q = np.arange(int(sr*.09))/sr; add(t+r.normal(0, .022), a*r.uniform(.3, 1)*sosfilt(butter(2, (120, 1500), 'band', fs=sr, output='sos'), r.normal(size=len(q)))*np.exp(-q*60))
def brass(t, midi, dur, a):
    q = np.arange(int(sr*dur))/sr; f = 440*2**((midi-69)/12); e = np.minimum(q/.16, 1)*np.minimum((dur-q)/.35, 1); y = 0
    for det in (-.12, .0, .13): ph = 2*np.pi*np.cumsum(f*2**(det/12)*(1+.0025*np.sin(2*np.pi*4.6*q)*np.minimum(q, 1)))/sr; y = y+sum(np.sin(h*ph)/h**(1.25+.9*(1-e)) for h in range(1, 15))
    add(t, a*y*e)
for b in range(64):
    t = b*B; steps(t, .16); drum(t, 52 if b % 2 == 0 else 60, .85 if b % 4 == 0 else .5, .30)
    if b % 8 in (3, 7): snare(t+B/2, .20); snare(t+B*.75, .26)
    if b % 4 == 2: snare(t, .30)
    if b % 16 == 15: [snare(t+B*k/6, .14+.03*k) for k in range(6)]
# D minor, falling
for bar, (notes, bass) in enumerate((((62, 65), 38), ((60, 65), 41), ((58, 62), 34), ((57, 61), 33), ((62, 65), 38), ((63, 67), 39), ((62, 58), 34), ((61, 57), 33))):
    t = bar*8*B; brass(t, bass, 8*B*.98, .085); brass(t, bass+12, 8*B*.96, .05)
    for m in notes: brass(t, m, 8*B*.94, .035)
for t, m, d in ((0, 74, 3), (3, 72, 1), (4, 70, 4), (8, 69, 3), (11, 70, 1), (12, 72, 4), (16, 70, 3), (19, 69, 1), (20, 65, 4), (24, 64, 6), (32, 74, 3), (35, 76, 1), (36, 77, 4), (40, 75, 3), (43, 74, 1), (44, 70, 4), (48, 69, 3), (51, 67, 1), (52, 65, 4), (56, 64, 3), (59, 61, 5)): brass(t*B, m-12, d*B*.96, .07)
wet = np.zeros(n)
for d, g in ((.043, .30), (.097, .26), (.171, .22), (.29, .18), (.43, .14), (.61, .10), (.83, .07)): wet += np.roll(x, int(d*sr))*g        # a street between high houses
x = np.tanh((x+wet)*.62)*.82; os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True); w = wave.open(sys.argv[1], 'wb'); w.setparams((1, 2, sr, n, 'NONE', '')); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
