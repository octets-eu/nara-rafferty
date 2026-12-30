"""Icon of the app out of the closed book of the journal. Usage: tools/venv/bin/python tools/installer/make_icon.py out.icns"""
import sys, os, subprocess, tempfile
from PIL import Image, ImageDraw
R = os.path.dirname(os.path.abspath(__file__))+'/../..'; m = Image.open(R+'/game/base/gfx/book/cover.jpg').convert('RGB').resize((1920, 1080), Image.LANCZOS).crop((462, 8, 1530, 1076)).resize((824, 824), Image.LANCZOS)
k = Image.new('L', (3296, 3296), 0); ImageDraw.Draw(k).rounded_rectangle((0, 0, 3295, 3295), 740, fill=255); o = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0)); o.paste(m, (100, 100), k.resize((824, 824), Image.LANCZOS))
with tempfile.TemporaryDirectory() as t:
    s = t+'/i.iconset'; os.mkdir(s)
    for n in (16, 32, 128, 256, 512): o.resize((n, n), Image.LANCZOS).save(s+'/icon_%dx%d.png' % (n, n)); o.resize((2*n, 2*n), Image.LANCZOS).save(s+'/icon_%dx%d@2x.png' % (n, n))
    subprocess.run(['iconutil', '-c', 'icns', '-o', sys.argv[1], s], check=True)
