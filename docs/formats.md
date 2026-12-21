# ROM map and formats

512 KB, LoROM, 16 banks of 32 KB, 2 KB of save RAM.

| Bank | Contents (USA) |
|---|---|
| 00 | Start-up, NMI/IRQ, game modes, player, map-block data, unpacker |
| 01-03 | Sprites. 03 also holds the credits music (`03E400`) |
| 04 | World map |
| 05 | Level loading, layer scrolling, message text, level tables (`05E000`) |
| 06 | Level layers |
| 07 | More layers, sprite lists (from `07C300`), sprite property tables (`07F000`) |
| 08-0B | Packed graphics |
| 0C | Backgrounds, castle scenes, credits |
| 0D | Level objects |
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

## Packed graphics

Fifty files are listed in three parallel byte tables at `00B992`, `00B9C4` and `00B9F6` (low, high, bank).
Player graphics at `08BFC0` are loaded separately. Streams run across bank boundaries.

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

## Message text

One byte per character, in the USA version from `05A5D9`: `$00`-`$19` A-Z, `$1A` !, `$1B` full stop, `$1C` hyphen,
`$1D` comma, `$1E` ?, `$1F` space, `$40`-`$59` a-z. Bit 7 marks the end of a line.
