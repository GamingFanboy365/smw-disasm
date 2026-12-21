# Working notes

## Method

1. **Trace.** Start at the vectors and follow every branch, carrying the 8/16-bit register flags. Subroutines are
   analysed for each combination of flags they are entered with.
2. **Parse assets.** Graphics, levels and sound are read by their own formats, so each piece's exact end is known.
3. **Match versions.** Walk two versions in step. This pairs about 98-99% of instructions for J, E0, E1 and SS, and
   94% for B, and stops exactly where code differs.
4. **Emit and rebuild.** The source must assemble to the original SHA-1. This proves the bytes are right, **not** that
   labels or comments are. A data table shown as code would still rebuild.

The sound program runs on another CPU, so it has its own tools. It is traced from `$0500` and through its command table,
written to `src/sound/`, and assembled back by `tools/spc700.py`; the result must equal the original bytes. The Japanese
program takes its names from the USA one by matching instructions. Names there were read from the code, not tested by ear.

## Traps we hit

- A missing pointer does not mean unused. Chocolate Island 2's rooms use two-byte pointers in a separate table.
- Jump tables have no stored length. Three lengths are set by hand in `tools/trace.py` (`SIZES`). One was first set
  too short, which made live fireworks code look dead.
- `LDX #$00` / `BEQ` always branches. Decoding past it produces nonsense.
- Packed graphics in Japan and Europe Rev 1 look like corruption until the offset order is swapped.

## Known limits

- Data labels assume a table is in the same bank as the code reading it. Where code sets another data bank, the label
  can be wrong. The bytes are still correct.
- "Unreachable" is a static result: it means no path was found, not that none can exist.
- RAM names are applied by address, so a location reused for something else shows its main name.
- Japanese voicing marks are separate tiles. Message boxes store the mark before its letter, map names after it.

## Data tables

`tools/assets.py` finds tilemaps, backgrounds, tile definitions and map data through the game's own pointer tables, so
it works on each version separately. Plain tables are listed in `config/data.txt` by USA address and carried over by
code matching. `tools/disasm.py` prints any table it could not place; four of the five missing in Japan are the English level-name
tables, which Japan does not have.

## To do

- Name more routines; the README shows the count. Names describe what the code does, and were read, not tested.
  Enemy names were assigned from the sprite ID each routine handles, cross-checked with a public list of sprite IDs.
  Routines whose purpose is unclear keep their `Sub_` address label instead of a guess.
- Document the remaining tables (about 5% of the ROM), mostly sprite drawing data in banks 01-03 and player data in bank 00.
- Put names to the songs and effects by listening; `docs/formats.md` lists them by number only.
- Check the candidate unused sprites for creation through tables.
