"""Our own menus, all pages of the journal. Structure: docs/JOURNAL.md. A page with tabs has no game behind it; pause is the only page over the game.
Packed into game/base/z_dv_menus.pk3 (loose files lose against the pk3 files of the game). Texts of the chapters come from docs/JOURNAL.md over tools/ui/chapters.py, pictures and fonts from tools/ui/make_book.py. Room for twelve chapters.
Usage: python3 make_menus.py"""
import os, re, zipfile
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../game/base'); OUT = {}
import sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ui')); from chapters import CHAPTERS, foes, FOE_Y, FOE_BOX, FOE_SIZE, FOE_STEP, NIL_SIZE
# --- parts of a page. All places on a page of 1280 x 720, as on the drawings --------------------------
INK, RUST, CREAM = '.212 .153 .114 1', '.541 .196 .071 1', '1 .94 .82 1'; HAND, TITLE = 5, 6          # fonts: the two behind the four of the game
R = lambda x, y, w, h: '%d %d %d %d' % (round(x/2), round(y*2/3), round(w/2), round(h*2/3)); S = lambda px: '%.4f' % (px*2/3/96)
def pic(name, shader, box, show=1, group=''):
    return '''		itemDef
		{
			name				%s
			%s
			style				WINDOW_STYLE_SHADER
			rect				%s
			background			"gfx/book/%s"
			forecolor			1 1 1 1
			visible				%d
			decoration
		}
''' % (name, 'group				%s' % group if group else '', R(*box), shader, show)
def words(name, x, y, w, size, what, col=INK, font=HAND, right=False):
    return '''		itemDef
		{
			name				%s
			style				WINDOW_STYLE_EMPTY
			rect				%s
			%s
			font				%d
			textscale			%s
			textalign			%s
			textalignx			%d
			textaligny			0
			forecolor			%s
			visible				1
			decoration
		}
''' % (name, R(x, y, w, size*1.3), what, font, S(size), 'ITEM_ALIGN_RIGHT' if right else 'ITEM_ALIGN_LEFT', round(w/2) if right else 0, col)
def line(name, x, y, w, h, size, what, focus, action, kind='ITEM_TYPE_BUTTON', extra=''):          # focus: what happens when it is chosen with mouse or keys
    pad = (h-size*1.14)/2-size*.15
    return '''		itemDef
		{
			name				%s
			style				WINDOW_STYLE_EMPTY
			type				%s
			rect				%s
			%s
			font				%d
			textscale			%s
			textalign			ITEM_ALIGN_LEFT
			textalignx			%d
			textaligny			%d
			forecolor			%s
			visible				1
			%s
			onFocus
			{
				%s
			}
			action
			{
				play			"sound/book/%s.wav" ;
				%s
			}
		}
''' % (name, kind, R(x, y, w, h), what, HAND, S(size), 14, round(pad*2/3), INK, extra, focus, 'turn3' if '\topen ' in action else 'close' if 'closeingame' in action else 'tap', action)
def mark(x, y, w, h): return 'hide tabs_on ;\n\t\t\t\tsetitemrect mark %s ;\n\t\t\t\tshow mark ;' % R(x, y, w, h)
def page(k): return '\n\t\t\t\thide pages ;\n\t\t\t\tshow page_%s ;' % k
CH = [c for c in CHAPTERS if not c.get('extra')]; EXTRA = [c for c in CHAPTERS if c.get('extra')]; assert len(CH) <= 12, 'more than twelve chapters: the list needs a second page'
# --- the frame of all pages: globals, the two lists of menus, a spread with tabs --------------------------------------------
def globals_(small, more=()):          # fonts in the order the game code counts them (1 to 4 belong to the game, 5 and 6 are ours), sounds, the pencil
    rows = [('smallFont', 'aurabesh', 18), ('mediumFont', 'ergoec', 18), ('bigFont', 'anewhope', 20), ('smallFont', 'arialnb', small), ('bigFont', 'dv_hand', 20), ('bigFont', 'dv_title', 20), ('cursor', 'gfx/book/pencil'), ('itemFocusSound', 'sound/book/touch.wav')]+list(more)
    return '{\n\tassetGlobalDef\n\t{\n'+''.join('\t\t%s "%s"%s\n' % (r[0], r[1], ' %d' % r[2] if len(r) > 2 else '') for r in rows)+'\t\tfadeClamp 1.0\n\t\tfadeCycle 1\n\t\tfadeAmount 0.1\n\t\tshadowColor 0.1 0.1 0.1 0.0\n\t}\n'
POWERS = [('forceChosenSound', 'sound/effects/hologram_on'), ('forceUnchosenSound', 'sound/effects/hologram_off'), ('datapadmoveRollSound', 'sound/player/roll1'), ('datapadmoveJumpSound', 'sound/weapons/force/jump')]+[('datapadmoveSaberSound%d' % i, 'sound/weapons/saber/saberhup%d' % i) for i in range(1, 7)]
TABS = (('start', 'mainMenu'), ('chapters', 'chapters'), ('options', 'options1'), ('quit', 'quitMenu'))
def spread(name, items, opened='', esc='', over=False, tab=None, closed='', prev=None, next_=None):          # over: the page lies over the game, without tabs and corners; prev, next_: (page, its name in the corner)
    t = ''; go = lambda p: 'close all ;\n\t\t\t\topen %s ;' % p
    if not over:
        for i, (k, menu) in enumerate(TABS):
            box = (1206, 62+146*i, 70, 140); t += pic('tab_'+k, 'tab_%s%s' % (k, '_on' if tab == k else ''), box)
            if tab != k: t += pic('tab_%s_on' % k, 'tab_%s_on' % k, box, 0, 'tabs_on')
            t += line(k+'button', *box, 25, 'text " "', 'hide mark ;\n\t\t\t\thide tabs_on ;\n\t\t\t\tshow tab_%s_on ;' % k, go(menu))
        for side, to in ((0, prev), (1, next_)):          # the corners say where they lead
            if not to: continue
            x = (60, 1158)[side]; w = 280; tx = (124, 1154-w)[side]
            t += pic('fold%d' % side, 'corner_'+('prev', 'next')[side], (x, 612, 62, 62))+words('to%d' % side, tx, 630, w, 24, 'text "%s"' % to[1], RUST, right=side == 1)+line('corner%d' % side, (x, tx)[side], 612, w+64, 62, 25, 'text " "', 'hide mark ;\n\t\t\t\thide tabs_on ;', go(to[0]))
    return '''
	menuDef
	{
		name					"%s"
		fullScreen				%d
		rect					0 0 640 480
		visible					%d
		focusColor				%s
		%s
		onOpen
		{
			%s
		}
		onClose
		{
			%s
		}
		onESC
		{
			%s
		}
''' % (name, not over, not over, CREAM, ''.join('%s { %s }\n\t\t' % (k, 'play "sound/book/%s.wav" ;\n\t\t\t\t' % snd+go(s[0])) for k, s, snd in (('onNext', next_, 'turn1'), ('onPrev', prev, 'turn2')) if s), ('' if over else 'hide tabs_on ;\n\t\t\t')+('play "sound/book/open.wav" ;\n\t\t\t' if over else '')+opened, closed, 'play "sound/book/%s.wav" ;\n\t\t\t' % ('close' if over else 'turn2')+(esc or go('mainMenu')))+(SHADE if over else '')+pic('paper', 'book' if over else 'spread', (0, 0, 1280, 720))+pic('mark', 'bookmark', (676, 180, 400, 56), 0)+items+t+'\t}\n'
SHADE = '''		itemDef
		{
			name				shade
			style				WINDOW_STYLE_FILLED
			rect				0 0 640 480
			backcolor			.02 .02 .03 .55
			visible				1
			decoration
		}
'''
def choice(name, i, label, action, y=250, x=676, w=400, extra=''): return line(name, x, y+58*i, w, 56, 31, 'text "%s"' % label, mark(x, y+58*i, w, 56), action, extra=extra)
PAGES = ['start', 'chapters']+[p+c['map'] for c in CH for p in ('desc_', 'state_', 'death_')]+['options1', 'options2', 'credits', 'quit']          # a page with tabs has no game behind it
LISTS = {'menus.txt': ['book_'+p for p in PAGES]+['error'], 'menus_debug.txt': ['book_start_debug', 'book_debug', 'book_chapters_debug']+['book_'+p for p in PAGES[2:]]+['error'], 'ingame.txt': ['book_pause', 'error', 'loadscreen']}
for f, l in LISTS.items(): OUT[f] = '// our own list, without saving, loading and the menus of the original campaign\n{\n'+''.join('	loadMenu { "ui/%s.menu" }\n' % n for n in l)+'}\n'
# --- how long a line is, from our own fonts -------------------------------------------------------------------------------------
import struct
def advances(f): d = open(BASE+'/fonts/%s.fontdat' % f, 'rb').read(); return [struct.unpack_from('<4h', d, 28*i)[2] for i in range(256)]
ADV = advances('dv_hand')
def wide(t, size): return sum(ADV[b] for b in t.encode('cp1252'))*size*2/3/96*2          # in units of the page
def wrap(t, size, w):
    L = ['']
    for q in t.split(' '):
        n = (L[-1]+' '+q).strip()
        if wide(n, size) > w and L[-1]: L.append(q)
        else: L[-1] = n
    return L
GO = lambda p: 'close all ;\n\t\t\t\topen %s ;' % p
def when(cvar, value, show=True): return 'cvarTest "%s"\n\t\t\t%s { "%s" }' % (cvar, 'showCvar' if show else 'hideCvar', value)
def only(item, cvar, value, show=True): return item.replace('visible				', when(cvar, value, show)+'\n\t\t\tvisible				')          # an item that is there for one value of a cvar only
def among(cvar, values, show=True): return 'cvarTest "%s"\n\t\t\t%s { %s }' % (cvar, 'showCvar' if show else 'hideCvar', ' ; '.join('"%s"' % v for v in values))
def begin(c, how, fresh): return 'close all ;\n\t\t\t\tsetcvar cl_paused "0" ;\n\t\t\t\tsetcvar dv_fresh "%d" ;\n\t\t\t\tsetcvar dv_loading "%s" ;\n\t\t\t\tsetcvar dv_open "%s" ;\n\t\t\t\texec "set cg_hudFiles %s; %s" ;' % (fresh, c['map'], '' if c.get('extra') else 'state_'+c['map'], c['hud'], how)
DIFF = 'cvar "g_spskill"\n\t\t\tcvarFloatList { "easy" 0 "medium" 1 "hard" 2 }'; VOICE = 'cvar "dv_voice"\n\t\t\tcvarStrList { "Irish", "irish", "Scottish", "scottish", "off", "off" }'
# places the loading page (UI_BookLoading in ui_main.cpp) uses too: title 692 78, tasks 692 140+40*i, tick 1128, Go 1078
TASKY = lambda i: 140+40*i
def tasks(c):
    b = ''
    for i, t in enumerate(c.get('tasks') or []):
        a, d = (t, t) if isinstance(t, str) else t; cv = 'dv_t_%s_%d' % (c['map'], i); y = TASKY(i); assert wide(a, 25) < 384 and wide(d, 25) < 432, (c['map'], 'task too long', a, round(wide(a, 25)), d, round(wide(d, 25)))
        b += only(words('open%d' % i, 692, y, 440, 25, 'text "%s"' % a), cv, '1', False)+only(words('done%d' % i, 692, y, 440, 25, 'text "%s"' % d, FAINT), cv, '1')+only(pic('tick%d' % i, 'tick', (1128, y, 32, 32)), cv, '1')
    return b
FAINT = '.42 .35 .28 1'; PALE = '.541 .196 .071 .55'
foe_lines = lambda c: 1+max([l for _, _, l in foes(c)] or [0])
def tally(c, y=None):          # the enemies as scribbles, the kills beside them (dv_k_<map>_<n>, "nil" unless dv_n_<map>_<n> is 1, dv_book.cpp); the loading page draws the same row
    if y is None: y = FOE_Y-FOE_STEP*(foe_lines(c)-1)          # the last line keeps its place
    assert not c.get('tasks') or TASKY(len(c['tasks'])) <= FOE_Y-FOE_STEP*(foe_lines(c)-1), (c['map'], 'the tasks reach into the row of the enemies')
    return ''.join(pic('foe%d' % i, 'foe_'+k, (x, y+FOE_STEP*l, FOE_BOX, FOE_BOX))+words('kills%d' % i, x+FOE_BOX, y+FOE_STEP*l+9, 100, FOE_SIZE, 'cvar "dv_k_%s_%d"' % (c['map'], i), RUST)+only(words('nil%d' % i, x+FOE_BOX, y+FOE_STEP*l+11, 60, NIL_SIZE, 'text "nil"', PALE), 'dv_n_%s_%d' % (c['map'], i), '1', False) for i, (k, x, l) in enumerate(foes(c)))
def brief(c):
    b = ''; y = 136; B_ = c.get('brief') or []; j = 0
    for i, t in enumerate(B_):
        for l in wrap(t, 26, 470): b += words('b%d' % j, 692, y, 480, 26, 'text "%s"' % l, RUST if i == len(B_)-1 else INK); y += 29; j += 1
        y += 12
    return b, y
# --- the pages in the order of leafing: start, chapters, briefing and notes of every chapter, options, quit ---------------------------
ORDER = [('mainMenu', 'Start'), ('chapters', 'Chapters')]+[p for c in CH for p in (('desc_'+c['map'], c['title']), ('state_'+c['map'], 'Notes'))]+[('options1', 'Options'), ('options2', 'Hands & Feet'), ('credits', 'Credits'), ('quitMenu', 'Quit')]
ORDER_D = ORDER[:1]+[('debug', 'Workshop')]+ORDER[1:]          # with -debug: one more page after the title
def turn(k, ORDER=ORDER):
    i = [p[0] for p in ORDER].index(k); pr = ORDER[i-1] if i else None; nx = ORDER[i+1] if i+1 < len(ORDER) else None
    if k.startswith('state_'): pr = (pr[0], 'Briefing')
    if pr and pr[0].startswith('state_'): pr = (pr[0], next(c['title'] for c in CH if 'state_'+c['map'] == pr[0]))
    if k == 'options2': pr = (pr[0], 'Eyes & Ears')
    return dict(prev=pr, next_=nx)
# start
body = pic('page', 'page_demo', (64, 56, 560, 610))+words('title', 690, 72, 480, 45, 'text "Nara Rafferty"', INK, TITLE)+words('subtitle', 692, 128, 480, 21, 'text "topples the Empire"', RUST, TITLE)
for c in CH: body += choice('continue_'+c['map'], 0, 'Continue: '+c['title'], GO('state_'+c['map']), 230, w=480, extra=when('dv_continue', c['map']))
for c in EXTRA[:1]: body += choice('demo', 1, c['title'], begin(c, 'devmap '+c['map'], 1), 230, w=480)
body += choice('credits', 2, 'Credits', GO('credits'), 230, w=480)
for f, o in (('', ORDER), ('_debug', ORDER_D)): OUT['book_start%s.menu' % f] = globals_(14)+spread('mainMenu', body, 'setfocus demo ;\n\t\t\t'+' ;\n\t\t\t'.join('setfocus continue_'+c['map'] for c in CH)+' ;', GO('quitMenu'), tab='start', **turn('mainMenu', o))+'}\n'
# the list of the chapters
body = ''.join(pic('page_'+c['map'], 'page_'+c['map'], (64, 56, 560, 610), int(i == 0), 'pages') for i, c in enumerate(CH))+words('title', 690, 72, 480, 45, 'text "Chapters"', INK, TITLE)
step = min(56, 440/len(CH)); size = min(31, step*.86); h = step*1.05
for i, c in enumerate(CH):
    yy = 158+step*i; body += line('level_'+c['map'], 676, yy, 370, h, size, 'text "%s"' % c['title'], mark(676, yy, 370, h)+page(c['map']), GO('desc_'+c['map']))+words('note_'+c['map'], 1040, yy+(h-size*.82*1.14)/2, 130, size*.82, 'cvar "dv_done_%s"' % c['map'], RUST, right=True)
for f, o in (('', ORDER), ('_debug', ORDER_D)): OUT['book_chapters%s.menu' % f] = '{\n'+spread('chapters', body, 'setfocus level_%s ;' % CH[0]['map'], tab='chapters', **turn('chapters', o))+'}\n'
for c in CH:
    k = c['map']; n = len(c['tasks']); fresh = begin(c, 'devmap '+k, 1); again = begin(c, 'load cp_'+k, 0)
    b, y = brief(c); assert y < 604, (k, 'the briefing is too long', y)
    OUT['book_desc_%s.menu' % k] = '{\n'+spread('desc_'+k, pic('page', 'page_'+k, (64, 56, 560, 610))+words('title', 692, 78, 480, 34, 'text "%s"' % c['title'], INK, TITLE)+b, tab='chapters', **turn('desc_'+k))+'}\n'
    # notes. dv_go_<map> (dv_book.cpp): f0 fresh or empty, c<i> there is a checkpoint and task i is open, w won
    body = pic('chart', 'chart_'+k, (64, 56, 560, 610))+words('title', 692, 78, 480, 34, 'text "%s"' % c['title'], INK, TITLE)+tasks(c)+tally(c); known = ['c%d' % i for i in range(n)]+['w']; vis = 'visible				'
    def go(name, i, act, test): box = (1078, TASKY(i)-9, 96, 48); return pic(name+'_', 'go', box).replace(vis, test+'\n\t\t\t'+vis)+line(name, *box, 25, 'text " "', 'hide mark ;\n\t\t\t\thide tabs_on ;', act, extra=test)
    body += go('go_f', 0, fresh, among('dv_go_'+k, known, False))+''.join(go('go_%d' % i, i, again, when('dv_go_'+k, 'c%d' % i)) for i in range(n))
    over_ = lambda name, act, val: line(name, 676, 500, 250, 48, 30, 'text "Start over"', mark(676, 500, 250, 48), act, extra=among('dv_go_'+k, val))
    body += over_('again', fresh, ['w'])+over_('ask', 'show sure ;', known[:-1])+line('sure', 940, 500, 130, 48, 27, 'text "Really?"', mark(932, 500, 130, 48), fresh).replace('visible				1', 'visible				0')
    body += words('best', 692, 560, 300, 23, 'cvar "dv_done_%s"' % k, RUST)
    OUT['book_state_%s.menu' % k] = '{\n'+spread('state_'+k, body, 'hide sure ;\n\t\t\tsetfocus go_f ;\n\t\t\t'+' ;\n\t\t\t'.join('setfocus go_%d' % i for i in range(n))+' ;', tab='chapters', **turn('state_'+k))+'}\n'
    # death: it takes the place of the notes
    body = pic('chart', 'chart_'+k, (64, 56, 560, 610))+pic('cross', 'cross', (0, 0, 34, 34))+words('why', 290, 87, 325, 22, 'cvar "dv_reason"', RUST)+words('title', 692, 78, 480, 34, 'text "%s"' % c['title'], INK, TITLE)+b+tally(c, y)
    for name, act, show in (('try', again, True), ('try_f', fresh, False)): body += line(name, 676, max(536, y+FOE_STEP*foe_lines(c)), 250, 54, 34, 'text "Try again"', mark(676, max(536, y+FOE_STEP*foe_lines(c)), 250, 54), act, extra=when('dv_has_'+k, '1', show))
    OUT['book_death_%s.menu' % k] = '{\n'+spread('death_'+k, body, 'setfocus try_f ;\n\t\t\tsetfocus try ;', tab='chapters', **turn('state_'+k))+'}\n'
# --- pause: the only page over the game, for every chapter, the demo and maps without a chapter (ceremony) -----------------------------
back = 'uiScript closeingame ;'; abort = 'close all ;\n\t\t\t\tsetcvar cl_paused "0" ;\n\t\t\t\texec "disconnect" ;'; body_ = ''
for c in CHAPTERS+[dict(map='', title='Nara Rafferty')]:
    k = c['map']; ch = k and not c.get('extra'); body = pic('chart', 'chart_'+k if ch else 'page_demo', (64, 56, 560, 610))+(pic('here', 'arrow_00', (0, 0, 44, 44)) if ch else '')+words('title', 692, 78, 480, 34, 'text "%s"' % c['title'], INK, TITLE)+(tasks(c)+tally(c) if ch else '')
    body += (choice('goon', 0, 'Continue', back, 440, w=260)+choice('abort', 1, 'Abort', abort, 440, w=260)).replace('hide tabs_on ;\n\t\t\t\t', '')
    body_ += spread('pause_'+k if k else 'ingameMainMenu', body, 'setfocus goon ;', back, True)
OUT['book_pause.menu'] = globals_(18, POWERS)+body_+'}\n'
# --- options and quit -----------------------------------------------------------------------------------------------------------------
KEYS = [('Hands & Feet', [('Forward', '+forward'), ('Back', '+back'), ('Step left', '+moveleft'), ('Step right', '+moveright'), ('Jump', '+moveup'), ('Crouch', '+movedown'), ('Walk slowly', '+speed'), ('Use, get on', '+use'), ('Fire', '+attack'), ('Scope, second fire', '+altattack'), ('Next weapon', 'weapnext'), ('Weapon before', 'weapprev'), ('From behind or not', 'cg_thirdperson !'), ('My notes', 'datapad')]),
        ('Tools & Tricks', [('Lightsaber', 'weapon 1'), ('Saber style', 'saberAttackCycle'), ('Blaster', 'weapon 3'), ('Sniper rifle', 'weapon 4'), ('Explosives', 'weapon 10'), ('Heal', 'force_heal'), ('Speed', 'force_speed'), ('Mind trick', 'force_distract'), ('Push', 'force_throw'), ('Pull', 'force_pull'), ('Shield', 'force_protect'), ('Use my power', '+useforce'), ('Next power', 'forcenext'), ('Power before', 'forceprev')])]
def row(name, side, i, label, what, kind, step=31, size=23, col=190, action='', y0=134):
    x = (96, 676)[side]; w = 484; y = y0+step*i; return line(name, x, y, w, step, size, 'text "%s"' % label, mark(x, y, w, step*1.06), action, kind, what+'\n\t\t\txoffset %d' % round(col/2+7))
P = dict(step=50, size=29, y0=150); body = words('head0', 110, 80, 460, 34, 'text "Eyes & Ears"', INK, TITLE)+words('head1', 692, 80, 460, 34, 'text "Head & Hands"', INK, TITLE)
for i, (l, c) in enumerate((('Brightness', '"r_gamma" 1 .5 3'), ('Sounds', '"s_volume" 1 0 1'), ('Music', '"s_musicvolume" 1 0 1'), ('Voices', '"s_volumevoice" 1 0 1'))): body += row('eye%d' % i, 0, i, l, 'cvarfloat %s' % c, 'ITEM_TYPE_SLIDER', col=160, **P)
body += row('eye4', 0, 4, 'My voice', VOICE, 'ITEM_TYPE_MULTI', col=160, **P)+row('hand0', 1, 0, 'Difficulty', DIFF, 'ITEM_TYPE_MULTI', **P)+row('hand1', 1, 1, 'Mouse speed', 'cvarfloat "sensitivity" 5 1 30', 'ITEM_TYPE_SLIDER', **P)
body += row('hand2', 1, 2, 'Invert mouse', 'cvar "ui_mousePitch"\n\t\t\tcvarFloatList { "no" 0 "yes" 1 }', 'ITEM_TYPE_MULTI', action='uiScript update ui_mousePitch ;', **P)+row('hand3', 1, 3, 'Cross to aim', 'cvar "cg_drawcrosshair"\n\t\t\tcvarFloatList { "no" 0 "yes" 1 }', 'ITEM_TYPE_MULTI', **P)
body += words('note', 692, 370, 480, 22, 'text "The difficulty counts from the next start of a chapter."', RUST)+pic('plant', 'fern', (300, 400, 190, 260))
OUT['book_options1.menu'] = '{\n'+spread('options1', body, 'uiScript getmousepitch ;', tab='options', **turn('options1'))+'}\n'
body = ''.join(words('head%d' % s, (110, 692)[s], 80, 460, 34, 'text "%s"' % t, INK, TITLE)+''.join(row('key%d_%d' % (s, i), s, i, l, 'cvar "%s"' % c, 'ITEM_TYPE_BIND') for i, (l, c) in enumerate(L)) for s, (t, L) in enumerate(KEYS))
body += words('how', 110, 582, 480, 22, 'text "Choose a line, then press the new key."', RUST)+words('how2', 692, 582, 480, 22, 'text "Backspace empties a line."', RUST)
OUT['book_options2.menu'] = '{\n'+spread('options2', body, 'uiScript loadControls ;', tab='options', closed='uiScript saveControls ;', **turn('options2'))+'}\n'
# the workshop, only with -debug (ui/menus_debug.txt): measures the speed in every level (cl_measure.cpp), shows the last result
body = words('head0', 110, 80, 460, 34, 'text "Workshop"', INK, TITLE)+choice('measure', 0, 'Measure this Mac', 'close all ;\n\t\t\t\texec "dv_measure" ;', 140, 96, 400)
for i, t in enumerate(('It walks through all levels by itself, about three minutes.', 'Best leave the mouse alone. Esc stops it.', 'Your checkpoints and times stay as they are.')): body += words('about%d' % i, 110, 206+27*i, 500, 22, 'text "%s"' % t, RUST)
body += row('fps', 0, 0, 'Pictures per second', 'cvar "cg_drawFPS"\n\t\t\tcvarFloatList { "off" 0 "shown" 1 }', 'ITEM_TYPE_MULTI', step=50, size=29, y0=330, col=250)+choice('logs', 0, 'Show the logs', 'exec "dv_showlogs" ;', 390, 96, 400)
body += words('about9', 110, 456, 500, 22, 'text "The Finder opens. Everything is in this folder."', RUST)+words('version', 110, 560, 460, 22, 'cvar "dv_version"', RUST)
body += words('head1', 692, 80, 460, 34, 'text "How fast is it?"', INK, TITLE)+words('col1', 900, 140, 130, 22, 'text "average"', RUST, right=True)+words('col2', 1040, 140, 130, 22, 'text "slowest place"', RUST, right=True)
for i, c in enumerate(EXTRA[:1]+CH): body += words('mt%d' % i, 692, 180+44*i, 290, 25, 'text "%s"' % c['title'])+words('ma%d' % i, 900, 180+44*i, 130, 25, 'cvar "dv_m_%s"' % c['map'], right=True)+words('ms%d' % i, 1040, 180+44*i, 130, 25, 'cvar "dv_ms_%s"' % c['map'], right=True)
body += words('unit', 692, 180+44*len(CH)+60, 480, 22, 'text "Pictures per second. 60 and more feels smooth."', RUST)+words('when', 692, 180+44*len(CH)+90, 480, 22, 'cvar "dv_m_note"', RUST)
OUT['book_debug.menu'] = '{\n'+spread('debug', body, 'setfocus measure ;', **turn('debug', ORDER_D))+'}\n'
# credits, the texts stand in docs/JOURNAL.md: red words, below them the others
def credits_():
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../docs/JOURNAL.md'), encoding='utf-8').read(); t = t[t.index('\n## Credits\n'):]; t = t[:t.index('\n## Quit')]; t = t.translate({0x2019: "'", 0x2018: "'", 0x201c: '"', 0x201d: '"', 0x2013: '-', 0x2014: '-'}).replace('"', "'")
    b = ''; n = 0
    for x, s in zip((110, 692), t.split('\n### ')[1:]):
        w = 460; b += words('head%d' % n, x, 80, w, 34, 'text "%s"' % s.split('\n')[0].rsplit(',', 1)[0].strip(), INK, TITLE); y = 142
        for l in s.split('\n')[1:]:
            small = l.startswith('Small print:'); m = re.match(r'- ([^:]+): *(.+)$', l)
            if not small and not m: continue
            if small: y += 14; part = [(q, 21, RUST) for q in wrap(l[12:].strip(), 21, w)]
            else: part = [(m[1], 20, RUST)]+[(q, 25, INK) for q in wrap(m[2], 25, w)]
            for q, size, col in part: n += 1; b += words('cr%d' % n, x, y, w+20, size, 'text "%s"' % q, col); y += round(size*1.12)
            y += 8
        e = re.search(r'\nLast line: *(.+)', s)
        if e: assert y < 540, ('JOURNAL.md: no room for the last line', y); b += words('last', x, 556, 480, 27, 'text "%s"' % e[1].strip(), INK, TITLE)
        assert y < 612, ('JOURNAL.md: too many credits on one page', s.split('\n')[0], y)
    return b
OUT['book_credits.menu'] = '{\n'+spread('credits', credits_(), **turn('credits'))+'}\n'
body = pic('plant', 'figure', (230, 200, 220, 300))+words('title', 692, 130, 480, 45, 'text "Close the book?"', INK, TITLE)+choice('no', 0, 'Not yet', GO('mainMenu'), 240)+choice('yes', 1, 'Yes, good night', 'uiScript Quit ;', 240)
OUT['book_quit.menu'] = '{\n'+spread('quitMenu', body, 'setfocus no ;', tab='quit', **turn('quitMenu'))+'}\n'
# --- the keys of a new player, our own list; saving and loading by hand have no key ----------------------------------------
KEYS = {
    'walk': dict(W='+forward', S='+back', A='+moveleft', D='+moveright', UPARROW='+forward', DOWNARROW='+back', LEFTARROW='+left', RIGHTARROW='+right', SHIFT='+speed', SPACE='+moveup', C='+movedown', V='+strafe'),
    'look': dict(PGUP='+lookup', PGDN='+lookdown', END='centerview', P='cg_thirdperson !'),
    'fight': dict(MOUSE1='+attack', MOUSE2='+altattack', MOUSE3='saberAttackCycle', CTRL='+attack', ALT='+altattack', L='saberAttackCycle'),
    'use': dict(ENTER='+use', R='+use', TAB='datapad', M='datapad'),
    'weapons': dict([(str(i), 'weapon %d' % i) for i in range(1, 9)]+[('9', 'weapon 13'), ('0', 'weapon 9'), ('-', 'weapon 10'), ('=', 'weapon 0'), ('[', 'weapprev'), (']', 'weapnext'), ('\\', 'weapongrabbed'), ('MWHEELUP', 'weapprev'), ('MWHEELDOWN', 'weapnext')]),
    'powers': dict(F='+useforce', Q='forceprev', E='forcenext', G='+force_grip', F1='force_throw', F2='force_pull', F3='force_speed', F4='force_sight', F5='force_absorb', F6='force_heal', F7='force_distract', F8='force_protect', F9='+force_drain'),
    'rest': {',': '+moveleft', '.': '+moveright', '/': '+mlook', '~': 'toggleconsole', '`': 'toggleconsole'}}
D = '// Nara Rafferty: the keys of a new player, written by tools/make_menus.py\nunbindall\n'+''.join('// %s\n' % g+''.join('bind %s "%s"\n' % k for k in b.items()) for g, b in KEYS.items())
for n, t in OUT.items():
    c = re.sub(r'//.*', '', re.sub(r'/\*.*?\*/', '', t, flags=re.S)); assert c.count('{') == c.count('}'), n
with zipfile.ZipFile(BASE+'/.menus.tmp', 'w', zipfile.ZIP_DEFLATED) as z:
    for n, t in OUT.items(): z.writestr('ui/'+n, t.encode('latin1'))
    z.writestr('default.cfg', D.encode('latin1'))
    z.write(BASE+'/gfx/book/cover.jpg', 'menu/splash.jpg')          # the closed book instead of the blue picture of the original
os.replace(BASE+'/.menus.tmp', BASE+'/z_dv_menus.pk3')        # a running game keeps its old file
print('ok', {n: t.count('itemDef') for n, t in OUT.items()})
