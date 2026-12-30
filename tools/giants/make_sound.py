"""Fire: low rumble and crackles, 12 seconds, loops without a click. Usage: venv/bin/python giants/make_sound.py out.wav"""
import numpy as np, wave, sys, os
r = np.random.default_rng(2); sr = 22050; n = sr*12; f = np.fft.rfftfreq(n, 1/sr); S = np.fft.rfft(r.normal(size=n)); a = np.fft.irfft(S*np.exp(-((f-60)/120)**2), n); b = np.fft.irfft(np.fft.rfft(r.normal(size=n))*(f > 250)/(1+(f/900)**1.5), n); env = np.fft.irfft(np.fft.rfft(r.normal(size=n))*(f < 5), n); env = .75+.25*env/abs(env).max(); x = a/a.std()*.5*env+b/b.std()*.16*env
for i in range(170):
    k = r.integers(0, n); L = int(sr*r.uniform(.002, .02)); t = np.arange(L*5); q = r.normal(size=len(t))*np.exp(-t/L)*r.pareto(2.2)*.55; x[(k+t) % n] += np.clip(q, -4, 4)
x = np.tanh(x*.5)*.6; os.makedirs(os.path.dirname(sys.argv[1]), exist_ok=True); w = wave.open(sys.argv[1], 'wb'); w.setparams((1, 2, sr, n, 'NONE', '')); w.writeframes((x*32767).astype('<i2').tobytes()); w.close()
