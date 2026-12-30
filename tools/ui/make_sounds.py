"""The sounds of the journal out of the recordings in tools/ui/sounds (RPG sounds by Kenney, www.kenney.nl, CC0): turn1 to turn3 a page turns, open and close the pause, tap a line is chosen, touch the bookmark moves (very soft).
Needs ffmpeg. Usage: tools/venv/bin/python tools/ui/make_sounds.py, then make_menus.py"""
import os, subprocess, wave, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); OUT=HERE+'/../../game/base/sound/book/'; SR=44100; os.makedirs(OUT,exist_ok=True)
# name: recording, loudness (of the loudest 50 ms), highest peak, speed
for name,(src,loud,top,speed) in dict(turn1=('bookFlip2',.10,.50,1.),turn2=('bookFlip2',.10,.50,.88),turn3=('bookFlip1',.09,.45,1.1),open=('bookOpen',.13,.70,.8),close=('bookClose',.12,.60,.9),tap=('bookPlace1',.06,.35,1.1),touch=('bookFlip3',.022,.16,1.)).items():
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',HERE+'/sounds/'+src+'.ogg','-ac','1','-ar',str(int(SR/speed)),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
    on=np.nonzero(np.abs(y)>.01*np.abs(y).max())[0]; y=y[max(0,on[0]-60):on[-1]+200]; k=int(SR*.05); rms=lambda z: np.sqrt(np.convolve(z*z,np.ones(k)/k,'same').max())
    if name[:4]=='turn': e=np.sqrt(np.convolve(y*y,np.hanning(k)/np.hanning(k).sum(),'same')); y=y/(e+.02*e.max())**.65          # the rustle louder, the slap at the end softer
    y=y*loud/rms(y); y=np.tanh(y/top)*top; f=int(SR*.012); y[-f:]*=np.linspace(1,0,f); y[:40]*=np.linspace(0,1,40)
    w=wave.open(OUT+name+'.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); w.close(); print(name,round(len(y)/SR,2),'s, peak',round(np.abs(y).max(),2),'loud',round(rms(y),3),' '.join('%d'%(100*np.abs(b).max()) for b in np.array_split(y,12)))
