"""Writes the small ICARUS scripts (.ibi) used by the mission. Usage: make_scripts.py <game/base dir>"""
import os, struct, sys
def s(t): b = t.encode() + b'\0'; return struct.pack('<ii', 4, len(b)) + b
def f(v): return struct.pack('<iif', 6, 4, v)
def block(i, *m): return struct.pack('<iiB', i, len(m), 0) + b''.join(m)
def put(k, v): return block(26, s(k), s(v) if isinstance(v, str) else f(v))
def affect(name, *b): return block(19, s(name), f(56.0)) + b''.join(b) + block(25)
S = {
 'mothma_wait': [put('SET_BEHAVIOR_STATE', 'BS_CINEMATIC'), put('SET_IGNOREENEMIES', 'true'), put('SET_IGNOREALERTS', 'true'), put('SET_NOTARGET', 'true')],
 'mothma_follow': [affect('mothma', put('SET_NOTARGET', 'false'), put('SET_IGNOREENEMIES', 'false'), put('SET_IGNOREALERTS', 'false'), put('SET_LEADER', 'player'), put('SET_BEHAVIOR_STATE', 'BS_FOLLOW_LEADER'), put('SET_FOLLOWDIST', 110.0))],
 'civil': [put('SET_NOTARGET', 'true'), put('SET_IGNOREENEMIES', 'true'), put('SET_IGNOREALERTS', 'true')],
 'civil_wander': [put('SET_NOTARGET', 'true'), put('SET_IGNOREENEMIES', 'true'), put('SET_IGNOREALERTS', 'true'), put('SET_BEHAVIOR_STATE', 'BS_WANDER')],
 'hunt': [put('SET_LOOK_FOR_ENEMIES', 'true'), put('SET_CHASE_ENEMIES', 'true'), put('SET_ENEMY', 'player')],
}
d = os.path.join(sys.argv[1], 'scripts/dv'); os.makedirs(d, exist_ok=True)
for n, b in S.items(): open(os.path.join(d, n + '.ibi'), 'wb').write(b'IBI\0' + struct.pack('<f', 1.57) + b''.join(b))
print(sorted(S))
