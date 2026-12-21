"""65816 opcode table. Modes are named after their operand encoding."""
_T = """
brk:i8 ora:dpxi cop:i8 ora:sr tsb:dp ora:dp asl:dp ora:dpil php:- ora:im asl:acc phd:- tsb:abs ora:abs asl:abs ora:long
bpl:r8 ora:dpiy ora:dpi ora:sriy trb:dp ora:dpx asl:dpx ora:dpily clc:- ora:absy inc:acc tcs:- trb:abs ora:absx asl:absx ora:longx
jsr:abs and:dpxi jsl:long and:sr bit:dp and:dp rol:dp and:dpil plp:- and:im rol:acc pld:- bit:abs and:abs rol:abs and:long
bmi:r8 and:dpiy and:dpi and:sriy bit:dpx and:dpx rol:dpx and:dpily sec:- and:absy dec:acc tsc:- bit:absx and:absx rol:absx and:longx
rti:- eor:dpxi wdm:i8 eor:sr mvp:mv eor:dp lsr:dp eor:dpil pha:- eor:im lsr:acc phk:- jmp:abs eor:abs lsr:abs eor:long
bvc:r8 eor:dpiy eor:dpi eor:sriy mvn:mv eor:dpx lsr:dpx eor:dpily cli:- eor:absy phy:- tcd:- jml:long eor:absx lsr:absx eor:longx
rts:- adc:dpxi per:r16 adc:sr stz:dp adc:dp ror:dp adc:dpil pla:- adc:im ror:acc rtl:- jmp:absi adc:abs ror:abs adc:long
bvs:r8 adc:dpiy adc:dpi adc:sriy stz:dpx adc:dpx ror:dpx adc:dpily sei:- adc:absy ply:- tdc:- jmp:absxi adc:absx ror:absx adc:longx
bra:r8 sta:dpxi brl:r16 sta:sr sty:dp sta:dp stx:dp sta:dpil dey:- bit:im txa:- phb:- sty:abs sta:abs stx:abs sta:long
bcc:r8 sta:dpiy sta:dpi sta:sriy sty:dpx sta:dpx stx:dpy sta:dpily tya:- sta:absy txs:- txy:- stz:abs sta:absx stz:absx sta:longx
ldy:ix lda:dpxi ldx:ix lda:sr ldy:dp lda:dp ldx:dp lda:dpil tay:- lda:im tax:- plb:- ldy:abs lda:abs ldx:abs lda:long
bcs:r8 lda:dpiy lda:dpi lda:sriy ldy:dpx lda:dpx ldx:dpy lda:dpily clv:- lda:absy tsx:- tyx:- ldy:absx lda:absx ldx:absy lda:longx
cpy:ix cmp:dpxi rep:i8 cmp:sr cpy:dp cmp:dp dec:dp cmp:dpil iny:- cmp:im dex:- wai:- cpy:abs cmp:abs dec:abs cmp:long
bne:r8 cmp:dpiy cmp:dpi cmp:sriy pei:dpi cmp:dpx dec:dpx cmp:dpily cld:- cmp:absy phx:- stp:- jml:absil cmp:absx dec:absx cmp:longx
cpx:ix sbc:dpxi sep:i8 sbc:sr cpx:dp sbc:dp inc:dp sbc:dpil inx:- sbc:im nop:- xba:- cpx:abs sbc:abs inc:abs sbc:long
beq:r8 sbc:dpiy sbc:dpi sbc:sriy pea:abs sbc:dpx inc:dpx sbc:dpily sed:- sbc:absy plx:- xce:- jsr:absxi sbc:absx inc:absx sbc:longx
"""
OPS = [tuple(x.split(':')) for x in _T.split()]
assert len(OPS) == 256
SIZE = {'-': 1, 'acc': 1, 'i8': 2, 'r8': 2, 'r16': 3, 'mv': 3}
for _m in 'dp dpx dpy dpi dpxi dpiy dpil dpily sr sriy'.split(): SIZE[_m] = 2
for _m in 'abs absx absy absi absxi absil'.split(): SIZE[_m] = 3
for _m in 'long longx'.split(): SIZE[_m] = 4
FMT = {'dp': '{}', 'dpx': '{},x', 'dpy': '{},y', 'dpi': '({})', 'dpxi': '({},x)', 'dpiy': '({}),y',
       'dpil': '[{}]', 'dpily': '[{}],y', 'sr': '{},s', 'sriy': '({},s),y', 'abs': '{}', 'absx': '{},x',
       'absy': '{},y', 'absi': '({})', 'absxi': '({},x)', 'absil': '[{}]', 'long': '{}', 'longx': '{},x'}

def size(op, m, x):
    mode = OPS[op][1]
    if mode == 'im': return 2 if m else 3
    if mode == 'ix': return 2 if x else 3
    return SIZE[mode]
