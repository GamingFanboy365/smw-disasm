"""SPC700 (sound CPU) opcode table, disassembler and assembler.

Operand codes: d direct page, s source direct page, a absolute, i immediate, r relative,
u high-page offset (pcall), m absolute address with bit number."""
import re

_T = {
 0x00:'nop',0x0d:'push psw',0x2d:'push a',0x4d:'push x',0x6d:'push y',0x8e:'pop psw',0xae:'pop a',0xce:'pop x',0xee:'pop y',
 0x0f:'brk',0x6f:'ret',0x7f:'reti',0x20:'clrp',0x40:'setp',0x60:'clrc',0x80:'setc',0xa0:'ei',0xc0:'di',0xe0:'clrv',0xed:'notc',
 0xef:'sleep',0xff:'stop',0x9f:'xcn a',0xbe:'das a',0xdf:'daa a',0x9e:'div ya,x',0xcf:'mul ya',
 0x5d:'mov x,a',0x7d:'mov a,x',0x9d:'mov x,sp',0xbd:'mov sp,x',0xdd:'mov a,y',0xfd:'mov y,a',0xaf:'mov (x)+,a',0xbf:'mov a,(x)+',
 0x10:'bpl r',0x30:'bmi r',0x50:'bvc r',0x70:'bvs r',0x90:'bcc r',0xb0:'bcs r',0xd0:'bne r',0xf0:'beq r',0x2f:'bra r',
 0x2e:'cbne d,r',0xde:'cbne d+x,r',0x6e:'dbnz d,r',0xfe:'dbnz y,r',0x1f:'jmp [a+x]',0x5f:'jmp a',0x3f:'call a',0x4f:'pcall u',
 0x1d:'dec x',0xdc:'dec y',0x9c:'dec a',0x3d:'inc x',0xfc:'inc y',0xbc:'inc a',
 0x1a:'decw d',0x3a:'incw d',0x5a:'cmpw ya,d',0x7a:'addw ya,d',0x9a:'subw ya,d',0xba:'movw ya,d',0xda:'movw d,ya',
 0x0e:'tset1 a',0x4e:'tclr1 a',0x0a:'or1 c,m',0x2a:'or1 c,/m',0x4a:'and1 c,m',0x6a:'and1 c,/m',0x8a:'eor1 c,m',0xaa:'mov1 c,m',
 0xca:'mov1 m,c',0xea:'not1 m',
 0xc8:'cmp x,i',0x3e:'cmp x,d',0x1e:'cmp x,a',0xad:'cmp y,i',0x7e:'cmp y,d',0x5e:'cmp y,a',
 0x8d:'mov y,i',0xcd:'mov x,i',0x8f:'mov d,i',0xfa:'mov d,s',
 0xe4:'mov a,d',0xe5:'mov a,a',0xe6:'mov a,(x)',0xe7:'mov a,[d+x]',0xe8:'mov a,i',0xf4:'mov a,d+x',0xf5:'mov a,a+x',0xf6:'mov a,a+y',0xf7:'mov a,[d]+y',
 0xe9:'mov x,a',0xf8:'mov x,d',0xf9:'mov x,d+y',0xeb:'mov y,d',0xec:'mov y,a',0xfb:'mov y,d+x',
 0xc4:'mov d,a',0xc5:'mov a,a',0xc6:'mov (x),a',0xc7:'mov [d+x],a',0xd4:'mov d+x,a',0xd5:'mov a+x,a',0xd6:'mov a+y,a',0xd7:'mov [d]+y,a',
 0xd8:'mov d,x',0xd9:'mov d+y,x',0xc9:'mov a,x',0xcb:'mov d,y',0xdb:'mov d+x,y',0xcc:'mov a,y'}
# "a" is ambiguous between accumulator and absolute: spell the absolute operands as "@"
_ABS = {0x1f:'jmp [@+x]',0x5f:'jmp @',0x3f:'call @',0x0e:'tset1 @',0x4e:'tclr1 @',0x1e:'cmp x,@',0x5e:'cmp y,@',0xe5:'mov a,@',0xf5:'mov a,@+x',
        0xf6:'mov a,@+y',0xe9:'mov x,@',0xec:'mov y,@',0xc5:'mov @,a',0xd5:'mov @+x,a',0xd6:'mov @+y,a',0xc9:'mov @,x',0xcc:'mov @,y'}
_T.update(_ABS)
for k, n in enumerate(('or', 'and', 'eor', 'cmp', 'adc', 'sbc')):
    b = k * 0x20
    for lo, f in {4:'a,d',5:'a,@',6:'a,(x)',7:'a,[d+x]',8:'a,i',9:'d,s',0x14:'a,d+x',0x15:'a,@+x',0x16:'a,@+y',0x17:'a,[d]+y',0x18:'d,i',0x19:'(x),(y)'}.items(): _T[b+lo] = f'{n} {f}'
for k, n in enumerate(('asl', 'rol', 'lsr', 'ror', 'dec', 'inc')):
    b = k * 0x20
    for lo, f in {0x0b:'d',0x0c:'@',0x1b:'d+x'}.items(): _T[b+lo] = f'{n} {f}'
    if k < 4: _T[b+0x1c] = f'{n} a'
for k in range(8):
    b = k * 0x20; _T[b+2] = f'set1 d.{k}'; _T[b+0x12] = f'clr1 d.{k}'; _T[b+3] = f'bbs d.{k},r'; _T[b+0x13] = f'bbc d.{k},r'
for k in range(16): _T[k*16+1] = f'tcall {k}'

TOK = re.compile(r'(?<![a-z0-9])([dsiru m@])(?![a-z0-9])'.replace(' ', ''))
SIZE = dict(d=1, s=1, i=1, r=1, u=1, m=2)
SIZE['@'] = 2
OPS = {}
for op, t in _T.items():
    mn, _, args = t.partition(' ')
    OPS[op] = (mn, args, TOK.findall(args))
assert len(OPS) == 256
def length(op): return 1 + sum(SIZE[k] for k in OPS[op][2])

def order(kinds):
    """Encoding order. Two-operand direct-page forms store the source or immediate byte first."""
    return kinds[::-1] if kinds in (['d', 's'], ['d', 'i']) else kinds

def decode(mem, a):
    """-> (length, mnemonic, args template, {kind: value}); relative operands become target addresses."""
    op = mem[a]; mn, args, kinds = OPS[op]; n = length(op); p = a + 1; v = {}
    for k in order(kinds):
        if SIZE[k] == 2: v[k] = mem[p] | mem[p+1] << 8; p += 2
        else: v[k] = mem[p]; p += 1
    if 'r' in v: v['r'] = a + n + (v['r'] ^ 0x80) - 0x80 & 0xffff
    if 'u' in v: v['u'] |= 0xff00
    return n, mn, args, v

# ---- assembler ----
_X = r'([^,\[\]()]+?)'
_P = {}
for op, (mn, args, kinds) in OPS.items():
    out, pos = '', 0
    for m in TOK.finditer(args):
        out += re.escape(args[pos:m.start()])
        out += {'i': '#' + _X, '@': '!' + _X, 'm': r'!([^,.]+)\.([0-7])'}.get(m[1], r'(?![!#(])' + _X); pos = m.end()
    _P.setdefault(mn, []).append((re.compile(out + re.escape(args[pos:]) + '$'), op, kinds))
for l in _P.values(): l.sort(key=lambda t: (len(t[2]), -len(t[0].pattern)))     # register forms first

class Assembler:
    """Directives: .org, .byte, .word, NAME = expr, label:.  Absolute operands are written with "!"."""
    def __init__(s): s.sym = {}
    def ev(s, e, final):
        e = re.sub(r'\$([0-9A-Fa-f]+)', r'0x\1', e.strip())
        tot, sign = 0, 1
        for t in re.findall(r'[+-]|[^+\-\s]+', e):
            if t == '+': sign = 1
            elif t == '-': sign = -1
            else:
                if re.match(r'0x|\d', t): v = int(t, 0)
                elif t in s.sym: v = s.sym[t]
                elif final: raise SystemExit(f'spc700: undefined symbol {t}')
                else: v = 0
                tot += sign * v
        return tot
    def run(s, text, base):
        lines = []
        for no, ln in enumerate(text.split('\n'), 1):
            ln = ln.split(';')[0].strip()
            if ln: lines.append((no, ln))
        for final in (False, True):
            pc = base; out = bytearray()
            for no, ln in lines:
                if m := re.match(r'(\w+):$', ln): s.sym[m[1]] = pc; continue
                if m := re.match(r'(\w+)\s*=\s*(.+)$', ln): s.sym[m[1]] = s.ev(m[2], final); continue
                mn, _, args = ln.partition(' '); args = args.strip()
                if mn in ('.byte', '.word'):
                    for t in args.split(','): out += (s.ev(t, final) & 0xffff).to_bytes(2, 'little') if mn == '.word' else bytes([s.ev(t, final) & 255])
                    pc = base + len(out); continue
                for rx, op, kinds in _P.get(mn, ()):
                    if m := rx.match(args): break
                else: raise SystemExit(f'spc700: line {no}: cannot assemble "{ln}"')
                g = iter(m.groups()); v = {}
                for k in kinds: v[k] = s.ev(next(g), final) | (int(next(g)) << 13 if k == 'm' else 0)
                n = length(op)
                if 'r' in v:
                    v['r'] -= pc + n
                    if final and not -128 <= v['r'] < 128: raise SystemExit(f'spc700: line {no}: branch out of range')
                out.append(op)
                for k in order(kinds): out += (v[k] & (0xffff if SIZE[k] == 2 else 255)).to_bytes(SIZE[k], 'little')
                pc += n
        return bytes(out)
