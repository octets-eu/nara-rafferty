"""Icon of the app out of icon.png (Nara, drawn by draw_icon.py). Usage: tools/venv/bin/python tools/installer/make_icon.py out.icns"""
import sys, os, subprocess, tempfile
from PIL import Image
o = Image.open(os.path.dirname(os.path.abspath(__file__))+'/icon.png').convert('RGBA')
with tempfile.TemporaryDirectory() as t:
    s = t+'/i.iconset'; os.mkdir(s)
    for n in (16, 32, 128, 256, 512): o.resize((n, n), Image.LANCZOS).save(s+'/icon_%dx%d.png' % (n, n)); o.resize((2*n, 2*n), Image.LANCZOS).save(s+'/icon_%dx%d@2x.png' % (n, n))
    subprocess.run(['iconutil', '-c', 'icns', '-o', sys.argv[1], s], check=True)
