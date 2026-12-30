"""Patch radiant.exe for macOS/CrossOver: query GL_LINK_STATUS instead of GL_VALIDATE_STATUS.

macOS fails glValidateProgram while no framebuffer is bound, which Radiant treats as fatal.
Usage: patch_radiant.py <original.exe> <patched.exe>
"""
import re, sys
data = open(sys.argv[1], 'rb').read()
pat = re.compile(rb'(\xba|\x41\xb8|\xc7\x44\x24.)\x83\x8b\x00\x00', re.S)
hits = [m.start() for m in pat.finditer(data)]
print('all 0x8B83 constants:', data.count(b'\x83\x8b\x00\x00'), 'instruction matches:', [hex(h) for h in hits])
if not 1 <= len(hits) <= 6:
    sys.exit('unexpected match count, not patching')
open(sys.argv[2], 'wb').write(pat.sub(lambda m: m.group(1) + b'\x82\x8b\x00\x00', data))
