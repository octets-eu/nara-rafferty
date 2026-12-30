"""The chapters of Nara's journal, one entry for every level. The texts come from docs/JOURNAL.md, everything else the book shows from here: start menu, loading page, briefing.
A new level needs one entry here, its pictures in tools/ui/sources, then: venv/bin/python ui/make_book.py; python3 make_menus.py; ../build_code.sh
Everything except map, title and hud may be missing, then that part of the page stays empty paper. The start menu makes room for twelve chapters by itself.

map       name of the map
title     as in the list of the start menu
place     heading of the left page while loading
hud       ui/jahud.txt or 1 (small numbers)
extra     True: not a chapter, stands below the list (a demonstration)
picture   (file, crop box, colour, whitening, brightness) of the watercolour. Only our own material: own_*.png come from own_view.py, which draws nothing that is not in our git, own_nara*.png from own_nara.py. A sixth value is the size of the brush, (9, 7) if missing, small for faces
quote     two short lines below the watercolour
keep      what she put into the book on the start page: (kind, data, note) with kind heather, fern, cloth (file, crop) or slip (lines, stamp)
chart     (file, crop box, round) of the painted map on the loading page; without it the watercolour is shown again
route     points on the chart from 0 to 1, the dots grow along it while the level loads and end at the cross
chartnote (text, x, y) her words on the chart page, in the units of a page of 1280 x 720
brief     the description, short paragraphs; the last one is written in red
tasks     up to seven short lines (open, done) for the page about the state; the order is that of the bits in DV_TaskBits (dv_mission.cpp)"""
CHAPTERS = [
    dict(map='village', title='Desert Village', place='The village', hud='ui/jahud.txt',
         picture=('own_village.png', (0, 0, 1780, 920), 1.2, .16, 1.0), quote='Sun, sand, soldiers.\nTwo of them I can do without.',
         keep=('slip', (['Cantina', '2 drinks', '1 chair, broken', 'pays: Dougal'], None), 'he says he never\nsigned that'),
         chart=('own_top_village.png', (250, 250, 2048, 2048), False), route=[(.43, .82), (.43, .72), (.44, .60), (.45, .47), (.43, .36)], chartnote=('through the gate,\nlike a customer', 400, 566),
         tasks=['Find Old Dougal in the cantina', 'Take the key from the commander', 'Free Mon Mothma', 'Bring her to the Falcon'],
         brief=['Mon Mothma sits in a cell in this village. Bring her out alive.', 'Old Dougal waits in the cantina. He knows where she is.', 'The commander carries the key. If he sees me first, he calls for help.', 'Once she is free, there will be an alarm. The Falcon lands outside the east gate.', 'They hear shots and come looking. Shoot, then move.']),
    dict(map='giants', title='Night of the Giants', place='The valley', hud='1',
         picture=('own_giants.png', (10, 0, 1790, 920), 1.0, .14, 1.1), quote='They are taller than me.\nMost of them have better manners.',
         keep=('cloth', ('../../../game/base/models/map_objects/gt/spirit1.jpg', (0, 0, 620, 512)), 'bark cloth, a present\nfrom a leaf. I think'),
         chart=('own_top_giants.png', (0, 0, 2048, 2048), True), route=[(.51, .92), (.50, .80), (.52, .70), (.50, .60), (.50, .52)], chartnote=('smoke in the middle,\nmoon in the north-east', 330, 578),
         tasks=['Free the leaf spirits, west', 'Free the giant on the hill, east', 'Free the giant at the landing field, north', 'Follow them home to the great fire'],
         brief=['Three camps, three cages, one night. Every cage has a switch beside it.', 'West, across the stream: the leaf spirits. East, on the hill: a giant. North, at the landing field: another one.', 'A small light on a hill marks a good place for a rifle.', 'Whoever is free walks home to the great fire. Soldiers fear them, I need not.', 'One shield station, inside the spirit house. Nowhere else.']),
    dict(map='empire', title='Empire Day', place='The house', hud='ui/jahud.txt',
         picture=('own_empire.png', (10, 0, 1790, 920), 1.15, .16, 1.1), quote='Thirty thousand in step.\nNot one of them dancing.',
         keep=('slip', (['Empire Day', 'standing place', 'row 7, in the rain'], 'VALID'), 'swapped it for a better\nseat, third floor'),
         chart=('house', None, False), route=None, chartnote=None,
         tasks=['Get the rifle, third floor', 'Shoot the Grand Moff', 'Up to the roof, to the X-wing'],
         brief=['The Grand Moff rides in the parade: white uniform, open car, two guards in red behind him.', 'The rifle lies in the armoury on the third floor. A shield covers his car from below: shoot from there or higher.', 'In four minutes he passes the house. The clock shows how long I can still hit him.', 'They will miss the rifle and come for me. The only shield station is in the armoury.', 'After the shot: up to the roof. An X-wing picks me up.']),
    dict(map='payday2', title='A Rainy Day', place='The park', hud='ui/jahud.txt',
         picture=('own_rain.png', (10, 0, 1790, 920), 1.2, .14, 1.06), quote='Not a cloud in the sky.\nBring a bucket.',
         keep=('slip', (['Wages', 'for: soldiers', 'from: everybody'], 'PAID'), 'found it at the wreck.\nStill warm'),
         chart=('own_top_rain.png', None, True), route=[(.115, .64), (.13, .56), (.19, .505), (.30, .50), (.41, .515)], chartnote=('two suns, four roofs,\none vault', 380, 574),
         tasks=['Get the commander, in the wreck', 'Clear the park and the roof of the bank', 'Stop the two with the rockets', 'Open the vault, loudly'], brief=[]),
    dict(map='island', title='The Last Books', place='The island', hud='ui/jahud.txt',
         picture=('island.jpg', (150, 250, 1770, 1080), 1.75, .30, 1.22), quote='Grey sea, grey sky, grey soldiers.\nI could get used to two of them.',
         keep=('heather', None, 'heather, from the hill\nwith the bad sniper'),
         chart=('island', None, False), route=[(.536, .97), (.505, .80), (.44, .65), (.36, .56), (.30, .535)], chartnote=('land here, look innocent', 330, 520),
         tasks=[('One book', 'Stones, and How to Talk to Them'), ('Another book', 'Nine Ways to Carry a Giant'), ('A third one', 'A Short History of Long Walks'), ('And a fourth', 'The Tide Comes Back, and Other Comforts'), ('The one nobody talks about', 'What the Fire Forgot'), ('Get off this island, somehow', 'Got off this island, with a borrowed ship')],
         brief=['Five books are left, hidden in the stone houses.', 'Soldiers outside a door? Then there is something worth reading inside.', 'They hear a rifle and they come looking. Shoot, then move.', 'Patrols ride speeders. So do I, if they leave one lying around.', 'No idea how to get off this island yet. Later.']),
    dict(map='demo', title='Meet Nara Rafferty', place='A stage', hud='ui/jahud.txt', extra=True,
         picture=('own_nara.png', None, 1.12, .10, 1.10, (4, 3)), quote='Me. My good side.', keep=None, chart=('own_nara_stage.png', None, False, (3, 2)), route=[(.12, 1.07), (.30, 1.10), (.50, 1.07), (.70, 1.11), (.88, 1.08)], chartnote=None, brief=['A stage, a corner in the rain, and me.', 'Stand still, and the picture walks around me. Move, and it follows.', 'Use shows a trick, and the next one, and the next. There are fourteen.', 'All weapons lie on the table, with more shots than anybody needs.', 'Soldiers wait in the south. They volunteered, more or less.']),
]

# the enemies of a chapter: scribble (scribbles.py) and how many there can be, for the room of the red number. All are shown from the beginning, so the row tells how hard the chapter is (user, 2026-12-29)
FOES = dict(village=[('trooper', 28), ('sniper', 5), ('officer', 1), ('rocket', 2), ('heavy', 2), ('boba', 1)], giants=[('trooper', 22), ('sniper', 3), ('officer', 1), ('rocket', 1), ('heavy', 1)],
            empire=[('trooper', 45), ('officer', 2), ('heavy', 5), ('moff', 1)], payday2=[('trooper', 24), ('sniper', 2), ('officer', 1), ('probe', 2), ('rocket', 2)], island=[('trooper', 39), ('sniper', 3), ('officer', 3), ('heavy', 1), ('rider', 10)])
FOE_Y, FOE_BOX, FOE_SIZE = 388, 45, 25          # the row on notes and pause, on a page of 1280 x 720
def roman(n):
    s = ''
    for v, t in ((100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'), (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')):
        while n >= v: s += t; n -= v
    return s
FOE_STEP, NIL_SIZE = 44, 22          # from line to line; no kill is "nil", smaller and paler than the numbers (user, 2026-12-29)
def foes(c, x0=688, x1=1172):          # [(scribble, x, line)], every number has room for its longest form. Two lines with common columns as soon as one gets wider than the text (user, 2026-12-29)
    import os, struct
    L = FOES.get(c['map'], [])
    if not L: return []
    d = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../game/base/fonts/dv_hand.fontdat'), 'rb').read(); w = lambda t, size=FOE_SIZE: sum(struct.unpack_from('<4h', d, 28*b)[2] for b in t.encode())*size*2/3/96*2
    W = [FOE_BOX+max([w('nil', NIL_SIZE)]+[w(roman(i)) for i in range(1, n+1)]) for _, n in L]
    for lines in (1, 2):
        n = -(-len(L)//lines); col = [max(W[i::n]) for i in range(n)]; gap = min(24, (x1-x0-sum(col))/max(1, n-1))
        if gap >= 10: return [(k, round(x0+sum(col[:i%n])+gap*(i%n)), i//n) for i, (k, _) in enumerate(L)]
    raise AssertionError((c['map'], 'too many enemies for two lines'))

def _journal():          # title, quote, briefing and tasks come from docs/JOURNAL.md, which the user edits too; what stands above is only used for what is missing there
    import os, re
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../docs/JOURNAL.md'), encoding='utf-8').read(); t = t[t.index('\n# Texts of the chapters'):]; t = t.translate({0x2019: "'", 0x2018: "'", 0x201c: '"', 0x201d: '"', 0x2013: '-', 0x2014: '-', 0x2026: '...'}); C = {c['map']: c for c in CHAPTERS}
    for s in re.split(r'\n## ', t)[1:]:
        L = [l.strip() for l in s.split('\n')]; title = L[0]; key = part = None; brief, tasks, quote = [], [], None
        for l in L[1:]:
            m = re.match(r'[-*] Map: *(\S+)$', l); q = re.match(r'[-*] Quote: *(.*)$', l)
            if m: key = m[1]
            elif q: quote = q[1].replace(' / ', '\n')
            elif re.match(r'#* *Briefing:?$', l): part = brief
            elif re.match(r'#* *Tasks:?$', l): part = tasks
            elif part is not None and (m := re.match(r'(?:[-*]|\d+\.) +(.+)$', l)): part.append(m[1])
        assert key in C, ('JOURNAL.md: the chapter "%s" has no known map' % title, key); c = C[key]; tasks = [tuple(x.strip() for x in k.split('->')) if '->' in k else k for k in tasks]
        assert len(tasks) == len(c.get('tasks') or []), ('JOURNAL.md: %s needs %d tasks, the game counts them' % (title, len(c.get('tasks') or [])), len(tasks)); c['title'] = title
        if quote: c['quote'] = quote
        if brief: c['brief'] = brief
        if tasks: c['tasks'] = tasks
_journal()
