"""Little pencil scribbles of the enemies for the notes, barely larger than a capital letter; next to them the kills in red Roman numerals (wish of the user, see docs-private/TODO.md).
Drawn by hand in numbers: every enemy is a list of lines in a square of 100, y goes down. Usage: tools/venv/bin/python tools/ui/scribbles.py <folder>     one picture for each, 256 x 256"""
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage as nd
def mir(p): return [(100-x, y) for x, y in p]
def circ(x, y, r, a0=0, a1=380): return [(x+r*np.cos(np.radians(a)), y+r*np.sin(np.radians(a))) for a in np.linspace(a0, a1, 14)]
L, F, S = 'line', 'fill', 'sharp'          # a soft line, a dark area, a line with corners; the number is the thickness
def helmet(x, y, k, w=6):
    q = lambda P: [(x+(a-50)*k, y+(b-50)*k) for a, b in P]; e = [(24, 45), (45, 48), (42, 60), (26, 57)]
    return [(L, w, q([(17, 62), (15, 36), (28, 14), (50, 7), (72, 14), (85, 36), (83, 62)])), (L, w, q([(17, 62), (23, 80), (37, 91), (63, 91), (77, 80), (83, 62)])), (L, w*.7, q([(17, 41), (50, 35), (83, 41)])), (F, 1, q(e)), (F, 1, q(mir(e))), (S, w*.7, q([(41, 68), (59, 68), (66, 83), (34, 83), (41, 68)])), (S, w*.6, q([(46, 69), (44, 82)])), (S, w*.6, q([(54, 69), (56, 82)])), (S, w*.7, q([(50, 52), (50, 62)]))]
FIG = dict(
    trooper=helmet(50, 50, 1),
    sniper=[(S, 6, [(2, 41), (72, 45)]), (S, 9, [(40, 45), (66, 47)]), (S, 7, [(38, 35), (54, 36)]), (S, 4, [(42, 37), (42, 43)]), (S, 4, [(51, 37), (51, 43)]), (S, 4, [(20, 43), (13, 62)]), (S, 4, [(20, 43), (28, 62)]), (L, 6, circ(76, 33, 10)), (L, 6, [(80, 44), (90, 52), (96, 66), (98, 82)]), (L, 6, [(76, 50), (68, 62), (54, 51)]), (L, 5, [(68, 62), (76, 74), (80, 84)]), (L, 4, [(6, 86), (40, 84), (99, 87)])],
    officer=[(L, 6, [(18, 33), (21, 13), (50, 6), (79, 13), (82, 33)]), (L, 5, [(18, 33), (50, 41), (82, 33)]), (F, 1, [(20, 38), (50, 46), (80, 38), (74, 52), (50, 58), (26, 52)]), (L, 5, circ(50, 24, 4)), (L, 6, [(28, 54), (30, 74), (42, 90), (50, 93), (58, 90), (70, 74), (72, 54)]), (S, 5, [(41, 78), (59, 76)]), (S, 4, [(50, 60), (48, 69), (52, 69)])],
    rocket=[(S, 5, [(3, 38), (6, 17), (92, 7), (94, 27), (3, 38)]), (L, 5, circ(5, 28, 9)), (F, 1, circ(5, 28, 5)), (S, 4, [(70, 10), (72, 29)]), (S, 4, [(97, 12), (103, 8)]), (S, 4, [(98, 18), (106, 18)])]+helmet(48, 66, .64, 6)+[(L, 5, [(24, 88), (14, 98)]), (L, 5, [(72, 88), (84, 98)])],
    heavy=[(S, 6, [(37, 30), (37, 11), (43, 4), (57, 4), (63, 11), (63, 30)]), (F, 1, [(39, 15), (61, 15), (61, 22), (39, 22)]), (S, 6, [(37, 30), (9, 26), (3, 34), (3, 53), (22, 55), (26, 40)]), (S, 6, mir([(37, 30), (9, 26), (3, 34), (3, 53), (22, 55), (26, 40)])), (S, 5, [(37, 30), (50, 38), (63, 30)]), (S, 5, [(26, 48), (28, 74)]), (S, 5, [(74, 48), (72, 58)]), (F, 1, [(4, 80), (72, 57), (77, 70), (9, 93)]), (F, 1, [(72, 54), (96, 47), (100, 62), (78, 72)]), (S, 8, [(0, 89), (8, 86)]), (S, 5, [(44, 80), (49, 91)]), (S, 5, [(12, 55), (20, 72)]), (S, 5, [(88, 55), (84, 66)]), (S, 6, [(33, 88), (32, 99)]), (S, 6, [(70, 76), (71, 99)])],
    boba=[(L, 6, [(20, 62), (17, 36), (28, 14), (48, 7), (68, 14), (79, 36), (76, 62)]), (L, 6, [(20, 62), (24, 90), (40, 95), (42, 80)]), (L, 6, [(76, 62), (72, 90), (56, 95), (54, 80)]), (F, 1, [(22, 39), (48, 43), (74, 39), (72, 53), (54, 56), (53, 88), (43, 88), (42, 56), (24, 53)]), (S, 5, [(82, 58), (84, 4)]), (S, 8, [(84, 4), (84, 14)]), (S, 6, [(78, 44), (84, 44)]), (S, 4, [(31, 20), (38, 27)])],
    moff=[(L, 5, [(34, 21), (33, 8), (50, 2), (67, 8), (66, 21)]), (F, 1, [(30, 20), (50, 25), (70, 20), (67, 29), (50, 32), (33, 29)]), (L, 5, [(36, 31), (38, 45), (50, 54), (62, 45), (64, 31)]), (F, 1, [(39, 44), (50, 38), (61, 44), (55, 46), (50, 44), (45, 46)]), (L, 6, [(42, 54), (20, 58), (7, 72), (4, 98)]), (L, 6, [(58, 54), (80, 58), (93, 72), (96, 98)]), (S, 5, [(50, 56), (50, 98)]), (S, 5, [(10, 64), (24, 57)]), (S, 5, [(90, 64), (76, 57)])]+[(F, 1, [(22+i*8, 70+j*9), (28+i*8, 70+j*9), (28+i*8, 76+j*9), (22+i*8, 76+j*9)]) for i in range(3) for j in range(2)]+[(L, 5, circ(70, 76, 6)), (S, 4, [(70, 84), (70, 92)])],
    probe=[(L, 6, [(20, 34), (24, 15), (50, 6), (76, 15), (80, 34)]), (L, 6, [(12, 36), (50, 43), (88, 36)]), (L, 6, [(12, 36), (18, 52), (50, 60), (82, 52), (88, 36)]), (F, 1, circ(50, 25, 8)), (L, 5, circ(29, 27, 4)), (L, 5, circ(71, 27, 4)), (S, 4, [(62, 8), (66, -8)]), (S, 5, [(28, 56), (14, 72), (20, 92), (12, 97)]), (S, 5, [(42, 60), (36, 80), (42, 100)]), (S, 5, [(58, 60), (66, 78), (58, 96)]), (S, 5, [(74, 55), (88, 70), (80, 86), (90, 93)])],
    rider=[(L, 6, [(2, 70), (26, 62), (74, 62), (96, 68), (88, 78), (40, 80), (2, 70)]), (S, 5, [(24, 63), (19, 48), (27, 46)]), (L, 6, circ(43, 21, 11)), (F, 1, [(33, 18), (44, 18), (44, 25), (34, 25)]), (L, 7, [(49, 33), (62, 42), (68, 60)]), (L, 6, [(50, 37), (40, 50), (26, 48)]), (L, 6, [(66, 60), (52, 64), (46, 78)]), (S, 4, [(82, 46), (100, 46)]), (S, 4, [(78, 54), (96, 54)]), (S, 4, [(10, 88), (34, 88)]), (S, 4, [(46, 91), (84, 91)])])
NAMES = dict(trooper='Trooper', sniper='Sniper', officer='Officer', rocket='Rocket trooper', heavy='Heavy soldier', boba='Boba Fett', moff='Grand Moff', rider='Speeder rider', probe='Probe droid')
def curve(P, sharp):
    P = np.array(P, float); out = []
    for i in range(len(P)-1):
        a, b, c, d = P[max(i-1, 0)], P[i], P[i+1], P[min(i+2, len(P)-1)]
        for t in np.linspace(0, 1, 120)[:-1]: out.append(b+(c-b)*t if sharp else .5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[P[-1]])
def noise(n, s, r): f = nd.gaussian_filter(r.normal(size=(n, n)), s); return f/f.std()
def scribble(name, size=256):
    """grey pencil on nothing, RGBA"""
    from PIL import ImageDraw
    K = 6; n = 128*K; r = np.random.default_rng(sum(map(ord, name))); A = np.zeros((n, n)); u = lambda p: (p*1.0+14)*K          # 14 units of room around the square of 100
    for kind, w, P in FIG[name]:
        if kind == F:
            m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).polygon([tuple(u(np.array(p))+r.normal(0, .5, 2)*K) for p in P], fill=255); A = np.maximum(A, .92*np.asarray(m, float)/255); continue
        for k in range(2):          # twice, the second time lighter and a little beside it
            C = curve(np.array(P, float)+r.normal(0, .55 if k == 0 else 1.5, (len(P), 2)), kind == S); m = Image.new('L', (n, n), 0); d = ImageDraw.Draw(m); N = len(C); press = 1+.22*np.sin(np.linspace(0, 3.1, N)+r.uniform(-.6, .6))-.12
            for i, p in enumerate(C): R = w*.5*K*press[i]*(.94 if k == 0 else .55)*min(1, .55+i/46, .55+(N-1-i)/46); x, y = u(p); d.ellipse((x-R, y-R, x+R, y+R), fill=255)
            A = np.maximum(A, (1. if k == 0 else .55)*np.asarray(m, float)/255)
    A = nd.gaussian_filter(A, 1.6)*np.clip(.90+.16*noise(n, 2.4, r)+.08*noise(n, 9, r), .35, 1); g = 52+10*noise(n, 5, r); c = np.stack([g+8, g+1, g-4, A*255], 2)
    return Image.fromarray(np.clip(c, 0, 255).astype('uint8')).resize((size, size), Image.LANCZOS)
if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True)
    for k in FIG: scribble(k).save(sys.argv[1]+'/%s.png' % k)
