#!/usr/bin/env python3
"""Disassemble the code from another game left in the prototype's empty places; writes docs/leftover_code.asm."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from versions import load, pc
from cpu65816 import OPS, FMT, size

# first and last address, 8-bit A?, 8-bit X/Y?
SEGMENTS = [(0x03D6D9, 0x03D6FF, 1, 0), (0x03E05C, 0x03E3FF, 0, 0), (0x058E1A, 0x058FFF, 1, 1), (0x06A5BC, 0x06A5FF, 1, 1),
            (0x06C964, 0x06CFFF, 1, 1), (0x0780ED, 0x0780FF, 1, 1), (0x07A17A, 0x07A5FF, 1, 1), (0x07C21A, 0x07C2FF, 1, 1)]
# tables between the routines: address, size, name, comment
DATA = {a: (n, nm, c) for a, n, nm, c in [
    (0x03E316, 0x03E400 - 0x03E316, 'MapData', 'Not studied. Tile and position tables would fit.'),
    (0x058EB6, 4, 'KnockbackFrameMask', 'Skip frames as the knockback runs out.'),
    (0x06A5CD, 16, 'Data_A5CD', ''),
    (0x06C9BB, 12, 'ThrowFrameTimes', 'Frames each throwing pose lasts; -1 where a pose waits.'),
    (0x06C9C7, 13, 'ThrowPoses', ''),
    (0x06CA14, 4, 'ThrowXSpeeds', 'Right, left, down, up.'),
    (0x06CA18, 4, 'ThrowYSpeeds', ''),
    (0x06CA94, 0x60, 'HeadTiles', 'X offset, Y offset, tile and flip: 24 poses each. Tile $47 is the side, $45 the front, $49 the back.'),
    (0x06CB50, 0xC0, 'SmallTiles', 'Eight tables of 24 poses for two 8 by 8 sprites: X, Y, tile and flip.'),
    (0x06CC96, 0x30, 'BodyTiles', 'Tile and flip: 24 poses each.'),
    (0x06CE3C, 8, 'ThrownHeadTiles', 'Front, side, back, side, then their flips. The same tiles as HeadTiles.'),
    (0x06CF1E, 24, 'WalkTables', 'X and Y speeds for four directions, turns and poses.'),
    (0x07A2D8, 9, 'RecoilJumps', ''),
    (0x07A320, 0x60, 'LedgeJumpSpeeds', 'Speed, height and time by distance: 32 entries each.'),
    (0x07A41C, 0x60, 'LedgeSideJumpSpeeds', 'As above for a sideways jump.'),
    (0x07A47C, 4, 'LedgeSideSteps', '-32 and 32.')]}
NAMES = {
    0x03E05C: ('', 'End of a loop over two-byte entries, 25 in all.'),
    0x03E06D: ('DrawFloorMap', 'Draws one floor of a dungeon map: 5 by 5 rooms of 4 by 4 tiles in a tilemap copy at $1000.\nEach room has four quarters. $700020 (save memory) holds a bit for each one visited; bit 7 of $700000, by\ndungeon number ($040C), shows unvisited rooms too, in another colour (the palette bits are cleared).'),
    0x03E1D8: ('PlaceMapMarker', 'Puts a blinking sprite on the map, or tile 3 if another floor is shown.'),
    0x03E202: ('DrawMapSprites', 'Places 8 by 8 sprites for the entries of one floor, 20 rows, from a packed list.'),
    0x03E2BD: ('FindFloorRooms', 'Room list for a floor: base pointer for the dungeon plus floor times 25.'),
    0x058E1A: ('', "End of a routine that compares the horizontal and vertical distance to the player and returns a direction."),
    0x058E31: ('PlayerSideX', 'Y = 1 if the player ($22) is left of enemy X; $0F = distance.'),
    0x058E46: ('PlayerSideY', 'Y = 1 if the player ($20) is above enemy X; $0E = distance. Counts the enemy\'s height ($0F70).'),
    0x058E5F: ('PointSideX', 'The same for the point in $04.'),
    0x058E72: ('PointSideY', 'The same for the point in $06.'),
    0x058E85: ('FlagPlayerNear', 'Counts in $47 if the player is within 48 pixels.'),
    0x058EA5: ('SkipIfInactive', "Leaves the caller unless the enemy's state is active."),
    0x058EBA: ('Knockback', 'While $0EA0 runs, moves the enemy with the knockback speeds ($0F30, $0F40), then leaves the caller.'),
    0x058F06: ('MoveXY', 'Applies both speeds.'), 0x058F0D: ('MoveX', 'MoveY, 16 bytes further on in the tables.'),
    0x058F19: ('MoveY', 'Adds a speed in 1/16 pixels to a 16-bit position.'),
    0x058F45: ('MoveZ', 'The same for the height.'),
    0x058F67: ('GetScreenPosition', 'Screen position from world and camera ($E2, $E8); leaves the caller when off screen.'),
    0x058FBC: ('GetScreenPosition2', 'The same with other offsets.'),
    0x06C964: ('', 'End of a turning routine: picks a direction and sometimes a random one ($06DFC7).'),
    0x06C99C: ('MaybeStartThrow', 'Starts a throw, if idle.'),
    0x06C9D4: ('ThrowPose', 'Runs the throw: stand still, step through the poses, let go at step 5.'),
    0x06CA1C: ('SpawnThrown', 'Creates the thrown head, remembers the thrower in $0D90 and flies out for $A0 counts.'),
    0x06CA60: ('DrawThrower', 'Draws the enemy in three parts: head, two small pieces, body.'),
    0x06CAF4: ('DrawHead', 'Not drawn while the head is in the air ($0D80).'),
    0x06CC10: ('DrawSmallPieces', ''), 0x06CCC6: ('DrawBody', ''),
    0x06CCFB: ('ThrowerTouch', 'Hurts the player on contact and is knocked back when hit by the sword.'),
    0x06CD55: ('ThrownHead', 'Flies towards the player while $0DA0 runs, changing speed by one step at a time, then homes in on its thrower.'),
    0x06CDEC: ('ThrownTouch', 'Hurts the player on contact; a hit with the sword turns it round.'),
    0x06CE44: ('DrawThrown', 'Four frames: front, side, back, side.'),
    0x06CE8A: ('CatchThrown', 'When it reaches the thrower, it vanishes and the thrower plays a catching pose.'),
    0x06CEDE: ('WalkerMain', 'Another enemy that walks in four directions.'),
    0x06CEFB: ('WalkerWall', ''), 0x06CF36: ('WalkerStep', 'Animation, touch and AI state ($0D80).'),
    0x07A17A: ('', "Middle of the player's walking code: jumps off a ledge when enough ledge tiles are touched."),
    0x07A202: ('SnapToWallY', 'Moves the player out of a wall to the 8-pixel grid.'),
    0x07A21D: ('SlideRoundCornerX', 'Moves the player sideways round a corner.'),
    0x07A25B: ('SlideThroughDoorX', 'The same, by which half of the screen the player is in.'),
    0x07A2BD: ('UndoMoveY', 'Takes back the vertical movement ($30).'),
    0x07A2E1: ('StartRecoil', "Sets the player's speed, height, time and state for a jump."),
    0x07A380: ('JumpUpLedge', 'Searches above the ledge for free ground, 16 pixels at a time, and sets the jump by the distance. Deep water at the end starts swimming ($0345).'),
    0x07A480: ('JumpSideLedge', 'The same for a sideways ledge.'),
    0x07A4E1: ('CheckTilesX', 'Horizontal tile checks: walls, moving floors ($0320), ice ($0348).'),
    0x07C21A: ('PushOutOfBlock', 'Stops the player at the edge of a pushable block and pushes them back up to 8 pixels.'),
}
ENDS = 'rts rtl rti jmp jml bra brl stp'.split()

def decode(r, p, m, x):
    o = pc(p); nm, md = OPS[r[o]]
    n = (2 if m else 3) if md == 'im' else (2 if x else 3) if md == 'ix' else size(r[o], m, x)
    return nm, md, n, int.from_bytes(r[o+1:o+n], 'little')

def target(p, nm, md, v):
    bk = p & 0xFF0000
    if md == 'r8': return bk | ((p + 2 + (v ^ 128) - 128) & 0xFFFF)
    if md == 'r16': return bk | ((p + 3 + (v ^ 32768) - 32768) & 0xFFFF)
    if nm in ('jsr', 'jmp') and md == 'abs': return bk | v

def trace(r, a, b, m, x):
    """Follow every path; what is left between routines is entered with 8-bit registers unless DATA lists it."""
    data = {q for d, (n, _, _) in DATA.items() for q in range(d, d + n)}
    ins, refs, cov, todo = {}, set(), set(), [(a, m, x)]
    while True:
        while todo:
            p, m, x = todo.pop()
            while a <= p <= b and p not in cov and p not in data:
                nm, md, n, v = decode(r, p, m, x)
                if p + n - 1 > b: break
                ins[p] = (nm, md, n, v); cov |= set(range(p, p + n))
                if nm == 'sep': m |= v >> 5 & 1; x |= v >> 4 & 1
                if nm == 'rep': m &= ~(v >> 5); x &= ~(v >> 4)
                t = target(p, nm, md, v)
                if t is not None: refs.add(t); todo.append((t, 1, 1) if nm == 'jsr' else (t, m, x))
                if nm in ENDS: break
                p += n
        rest = [p for p in range(a, b + 1) if p not in cov and p not in data and p + 3 <= b]
        if not rest: return ins, refs
        if rest[0] in ins: return ins, refs
        n0 = len(cov); todo = [(rest[0], 1, 1)]
        if decode(r, rest[0], 1, 1)[2] + rest[0] - 1 > b: return ins, refs

def listing():
    r = load('B'); out = ["; Code of another game in the empty places of the US prototype (B). Generated by tools/leftovers.py.",
        '; Nothing in Super Mario World calls it, and it is not assembled into any ROM: the bytes themselves are in src/B.',
        '; Each piece is cut off at both ends, so labels outside it have no code here. Names are ours, from reading the code.']
    tot = [0, 0]
    for a, b, m, x in SEGMENTS:
        ins, refs = trace(r, a, b, m, x)
        out += ['', '; ' + '-'*100, f'; {a:06X}-{b:06X}, {b-a+1} bytes', '']
        lab = lambda t: NAMES[t][0] if t in NAMES and NAMES[t][0] else f'loc_{t:06X}'
        tab = lambda p, v: next((nm + (f'+{(p & 0xFF0000 | v) - d}' if (p & 0xFF0000 | v) != d else '') for d, (n, nm, _) in DATA.items() if d <= (p & 0xFF0000 | v) < d + n), None)
        p = a
        while p <= b:
            if p in DATA:
                n, nm, c = DATA[p]; out += [''] + ([f'; {c}'] if c else []) + [f'{nm}:']
                for q in range(p, p + n, 16): out.append('    .byte ' + ', '.join(f'${z:02X}' for z in r[pc(q):pc(min(q + 16, p + n))]) + f'  ; {q:06X}')
                tot[1] += n; p += n; continue
            if p in NAMES: out += [''][:out[-1] != ''] + ['; ' + l for l in NAMES[p][1].split('\n') if l]
            if p in refs or p in NAMES and NAMES[p][0]: out.append(lab(p) + ':')
            if p in ins:
                nm, md, n, v = ins[p]; t = target(p, nm, md, v)
                if t is not None: arg = lab(t)
                elif md in FMT: arg = FMT[md].format((md in ('abs', 'absx', 'absy') and v >= 0x8000 and tab(p, v)) or f'${v:0{2*n-2}X}')
                elif n == 1: arg = 'a' if md == 'acc' else ''
                else: arg = f'#${v:0{2*n-2}X}'
                out.append(f'    {nm} {arg}'.rstrip().ljust(36) + f'; {p:06X}')
                tot[0] += n; p += n
            else:
                e = p
                while e <= b and e not in ins and e not in DATA: e += 1
                out.append('    .byte ' + ', '.join(f'${z:02X}' for z in r[pc(p):pc(e)]) + f'  ; {p:06X}, cut off'); p = e
    return '\n'.join(out) + '\n', tot

if __name__ == '__main__':
    s, tot = listing()
    open(os.path.join(os.path.dirname(__file__), '..', 'docs', 'leftover_code.asm'), 'w').write(s)
    print(f'{tot[0]} bytes of code, {tot[1]} of tables')
