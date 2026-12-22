# ROM map and formats

512 KB, LoROM, 16 banks of 32 KB, 2 KB of save RAM.

| Bank | Contents (USA) |
|---|---|
| 00 | Start-up, NMI/IRQ, game modes, player, map-block data, unpacker |
| 01-03 | Sprites. 03 also holds the credits music (`03E400`) |
| 04 | World map, including its background and events |
| 05 | Level loading, layer scrolling, message text, layer 3 tilemaps, level tables (`05E000`) |
| 06 | Level layers |
| 07 | More layers, sprite lists (from `07C300`), sprite property tables (`07F000`) |
| 08-0B | Packed graphics; 08 starts with the player's |
| 0C | Map events, backgrounds, castle scenes, credits, map grid (`0CF7DF`) |
| 0D | Tile definitions, level objects, cast screens (`0DF300`) |
| 0E | Sound program, sound effects, music |
| 0F | Instrument samples |

## Jump tables

`jsl JumpThroughTable16` (`0086DF`) is followed directly by a word table; the routine pops its own return address
to find it and jumps to entry A. `JumpThroughTable24` (`0086FA`) does the same with three-byte entries. The main
ones are game modes (`009329`, 42 entries), player states (`00C599`, 14), and sprite set-up and
per-frame handlers (`01817D` and `0185CC`, 201 each).

## Levels

| Table | Entry | Contents |
|---|---|---|
| `05E000` | 3 bytes × 512 | Layer 1 |
| `05E600` | 3 bytes × 512 | Layer 2. Bank byte `$FF` means a background in bank 0C instead of objects |
| `05EC00` | 2 bytes × 512 | Sprites, in bank 07 |

**Header**, from `ParseLevelHeader` (`0584E3`):

| Byte | Bits | Meaning |
|---|---|---|
| 0 | `bbbLLLLL` | Background palette; length in screens minus one |
| 1 | `cccMMMMM` | Back-area colour; level mode |
| 2 | `3mmmSSSS` | Layer 3 priority; music; sprite graphics set |
| 3 | `ttpppfff` | Time limit; sprite palette; foreground palette |
| 4 | `iivvTTTT` | Item memory; vertical scroll; tileset |

**Objects** follow until `$FF`. Each is three bytes, `NBBYYYYY bbbbXXXX SSSSSSSS`: next-screen flag, object number
`BBbbbb`, position, and size or settings. Number 0 makes it an *extended object*, whose number is the third byte.
Extended object 0 is a screen exit and has a fourth byte, the destination.

**Sprites** are one header byte, then three bytes each until `$FF`. The third is the sprite ID.

This grammar reads all 512 levels in all six base versions with no overlaps, which is good evidence that it is right.

**Entrances.** Four bytes per level in four tables, `05F000`, `05F200`, `05F400` and `05F600`. The start positions are
picked from short lists at `05D708`-`05D75F`.

| Table | Bits | Meaning |
|---|---|---|
| `05F000` | `ssssyyyy` | How layer 2 scrolls; player Y |
| `05F200` | `33eeexxx` | Layer 3 setting; way of entering (pipe, door and so on); player X |
| `05F400` | `mmmmffbb` | Midway screen; layer 1 Y; layer 2 Y |
| `05F600` | `nvvSSSSS` | Skip the walk-in scene; vertical-level flags (`$5B`); screen |

Secondary entrances, 512 of them, use `05F800` (level, low byte), `05FA00` (`bbffyyyy`), `05FC00` (`xxxSSSSS`) and
`05FE00` (way of entering, bits 0-2).

## Tile definitions

Levels are built from 16 x 16 tiles. A definition is eight bytes: four words (tile and attributes), column by column.
Of the 512 tiles, 334 are shared by every tileset (`0D8000`) and 178 come from the tileset's own list, found through
`058000`. The bits at `0581BB` say which is which: set means shared. Both lists are stored without gaps, so a tile's
position is the number of tiles of the same kind before it. The 15 tilesets share five lists. Tilesets 0 and 7 then replace
eight tiles with those at `0D8A70`. Backgrounds have 512 definitions of their own at `0D9100`, and the map 193 at `05D000`.

## Backgrounds

Run-length data, used for level backgrounds and credits scenes. A control byte with bit 7 clear means copy the next *n*+1
bytes; with bit 7 set, repeat the next byte (*n* & `$7F`)+1 times. `FF FF` ends it. The result is one byte per 16 x 16 tile.
Backgrounds from `0CE8FE` up use the second page of 256 definitions; the choice is made from the address alone.

## Stripe images

The common format for text and other screen changes, queued through `StripeImage`, which indexes 86 pointers at `0084D0`.
Each stripe has a four-byte header: video address, high byte first, then length minus one, also high byte first, with bit 15
for vertical and bit 14 for "repeat one tile". Tile and attribute pairs follow. A byte with bit 7 set ends the image. The layer 3
scenery of levels (water, mist, cages) uses the same format, through `059000`: three pointers for each of 15 tilesets.

## The map

| ROM | Contents |
|---|---|
| `0CF7DF` | Layer 1: 2,048 bytes, two pages of 32 x 32 tiles, each stored as four 16 x 16 blocks. The first page is the main map, the second holds the submaps |
| `04A533`, `04C02B` | Layer 2: tile numbers, then attributes. Run-length data as above, but it stops at a set size |
| `0C8000`, `0C8D00` | Tiles that events draw on layer 2, and their attributes (run-length) |
| `04D678` | Directions each level opens |
| `05D608` | Event each level sets off |
| `04E359`, `04DD8D` | Which pieces an event draws, and the pieces |
| `04D85D`, `04DA1D`, `04DA33` | The layer 1 tile an event changes, and what it changes from and to |
| `048431`-`0484D3` | Pipes and stars: 27 entrances and where they lead |
| `049964`, `0499AA` | Paths that cross from one submap to another |

Tiles `$56`-`$80` of layer 1 are level spots. The game numbers them in grid order when it loads the map, and that number
is the level's slot, so moving one spot would renumber all the later ones.

An event piece is a source and a destination. Sources below `$900` are 6 x 6 tiles and the rest 2 x 2.

## Packed graphics

Fifty files are listed in three parallel byte tables at `00B992`, `00B9C4` and `00B9F6` (low, high, bank).
Two more are loaded separately: `088000`, 16,320 bytes that unpack to 23,808 of player graphics, and `08BFC0`. Streams run across bank boundaries.

A command byte is `CCCLLLLL` (length minus one). If `CCC` is 7, it is `111CCCLL LLLLLLLL` instead. `$FF` ends the file.

| Command | Action |
|---|---|
| 0 | Copy bytes |
| 1 | Repeat one byte |
| 2 | Alternate two bytes |
| 3 | Repeat a byte, adding one each time |
| 4+ | Copy from earlier output, at a 16-bit offset |

The offset is stored high byte first in B, U, E0 and SS, but **low byte first in J and E1**.

## Sound uploads

`UploadToSPC` (`008079`) sends blocks of *size, destination, data*. Size 0 ends the upload and gives the start address.

| ROM | Destination | Contents |
|---|---|---|
| `0E8000` | `$0500` | Sound program |
| `0E8E42` | `$5570` | Sound effects |
| `0E98B1` | `$1360` | Map music |
| `0EAED6` | `$1360` | Level music |
| `03E400` | `$1360` | Credits music |
| `0F8000` | `$8000`, `$8100` | Sample table and samples |

### Talking to the sound program

The main CPU writes four mailboxes each frame; the program echoes each one back.

| Port | Variable | Voice | Meaning |
|---|---|---|---|
| 0 | `SoundPort0` (`1DF9`) | 5th | Effects `$01`-`$2A`. `$FF`: speed the music up and play the time warning, `$1D`, on ports 0 and 3 |
| 1 | `SoundPort1` (`1DFA`) | 8th | Built into the program: `$01` jump, `$04` grinders and the creating blocks. `$02`/`$03` turn the extra drum track on and off as the player mounts and leaves Yoshi. `$FF` stop everything and wait for an upload |
| 2 | `MusicPort` (`1DFB`) | all | Song number. `$80` and up: fade out |
| 3 | `SoundPort3` (`1DFC`) | 7th | Effects `$01`-`$34` |

An effect takes its voice away from the music until it ends, then the music's instrument is restored. The Yoshi drums are
the 6th voice, and are only muted in songs 1, 2, 3 and 6. Port 0 effect `$11` stops
the music when it ends, and the next port 0 effect starts it again; the game's pause uses `$11` and `$12` for this.

### Music

`$1360` holds one word per song: 9 in the map bank, 29 in the level bank, 12 in the credits bank (four songs, listed
three times). A song is a list of words: a pattern address, or a loop count below `$100` followed by its target, or 0 to
end. A pattern is eight track addresses. In a track:

| Byte | Meaning |
|---|---|
| `$00` | End |
| `$01`-`$7F` | Note length; a second byte below `$80` sets gate time (high digit) and volume (low digit) |
| `$80`-`$C5` | Note |
| `$C6`, `$C7` | Tie, rest |
| `$D0`-`$D9` | Drums |
| `$DA`-`$F2` | Commands, named in `CommandTable` in `src/sound/world.asm` |

Tempo is added to an 8-bit counter every 2 ms, and each overflow is one music tick.

### Sound effects

`$5570` holds 19 instruments of nine bytes, then address tables for port 3 (`$561B`) and port 0 (`$5683`), the effects,
and from `$5F46` the music's 19 instruments (five bytes) and 9 drums (six bytes). An effect is a length, up to two
volumes (both sides, or left and right), then a note. `$DA` picks an instrument, or noise on port 3 if bit 7 is set;
`$DD` plays a note with a slide, `$EB` slides on, `$FF` repeats, and `$00` ends.

## Message text

One byte per character, in the USA version from `05A5D9`: `$00`-`$19` A-Z, `$1A` !, `$1B` full stop, `$1C` hyphen,
`$1D` comma, `$1E` ?, `$1F` space, `$40`-`$59` a-z. Bit 7 marks the end of a line. `$64`-`$6A` are the digits 1-7, `$6B` 0,
`$5A` #, `$5D` an apostrophe. `$32`-`$37` and `$38`-`$3C` hold ILLUSION and YELLOW in narrow lettering.

A message is eight lines of up to 18 characters, padded with spaces after an end mark. Messages are found by level:
`05A590` lists the level for each one (bit 7 selects the second box in that level), and `05A5A7` its offset.

## Map level names

`04A0FC` holds one word per map level, made of three indexes: high byte, high nibble, low nibble. Each picks an
offset from its own table (`049C91`, `049CCF`, `049CED`) into the shared text at `049AC5`, in the message font. The
pieces are joined and cut or padded to 19 characters, so "YELLOW SWITCH PALACE" fits only because of its narrow tiles.

## Credits

Rows start at `0C95C7`, and the word table at `0C9D18` gives the offset for each row on the scroll. A row is: column,
data length minus one, then tile and attribute pairs. `$FF` is a blank row. Titles use `$0A`-`$23` for A-Z. Names use
letters two tiles high: `$C0`-`$CF` for A-P and `$E0`-`$E9` for Q-Z, with the lower half `$10` further on in a second row.

## Cast screens

`0DF300` holds stripe images, one per screen, each ended by `$FF`; a second `$FF` ends the set. Stripe: VRAM address
(high byte first), length minus one with flags (bit 14 = repeat one tile, bit 15 = vertical), then tiles and attributes.
Names are the stripes with attribute `$38`. `0DFE49` holds the names that replace some of them after Funky, ended by
`$FFFF`; see `docs/versions.md`.

`tools/text.py` prints all of this; `--diff` compares versions.

Each screen also has a small level layout (`0CAD58`), a background (`0CAD72`) and a list of sprites at `0CAF11`: X, Y,
tile, attributes, ending with `$FF`. Bit 5 of the attributes makes a sprite scroll with the background instead of the ground.

## Japanese text

Kana live on the second tile page of the layer 3 font; `KANA` in `tools/text.py` is the table. Tiles `$59` and `$5B` are
the voicing marks and are drawn in the row above the letter, so they take a byte but no column.

- **Message boxes** (offsets at `05A59F`, text at `05A5D1`, Japanese addresses): 25 messages, each four lines of exactly
  18 letters. No terminator. A mark comes *before* its letter.
- **Map level names** (`04A040`, one word per slot; text at `049A84`): up to three pieces, each ending on a byte with bit 7
  set. A mark comes *after* its letter. Bits 0-3 pick the last piece, 4-7 the middle one and 8-12 the first. Bits 13 and
  14-15 pick what joins them, either `の` or a space.
