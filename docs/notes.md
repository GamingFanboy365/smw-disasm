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
- **Tables read from before their start.** An index that starts at 1, 8 or 12 makes the operand point into the code or table
  before the data, so the data looks unread. `CastleLevels`, `BonusBlockDirections` and the Bullet Bill generator tables were found this way.

## Known limits

- Data labels assume a table is in the same bank as the code reading it. Where code sets another data bank, the label
  can be wrong. The bytes are still correct.
- "Unreachable" is a static result: it means no path was found, not that none can exist.
- RAM names are applied by address, so a location reused for something else shows its main name.
- Japanese voicing marks are separate tiles. Message boxes store the mark before its letter, map names after it.

## Data tables

`tools/assets.py` finds tilemaps, backgrounds, tile definitions and map data through the game's own pointer tables, so
it works on each version separately. Plain tables are listed in `config/data.txt` by USA address and carried over by
code matching. `tools/disasm.py` prints any table it could not place. In Japan these are mostly
text tables, which differ or don't exist there; in Europe, the gravity tables, which have another format.

## Table names

Every table the tools could find now has a name written by hand in `config/data.txt`, so `config/inferred.txt` is empty. The
names come from reading the code around each table, and most were then tested by changing the table in an emulator (see
`docs/testing.md`). Names
ending in `High` are the high bytes that go with the table before them. Level objects are named by number: `Obj3FSet1`
is object `$3F` in object set 1 (there are five sets, 0-4), and `ExtObject47` is extended object `$47`. The names say
which block goes where (top, left, end), not what the object looks like.

## Inferred tables

`tools/infer.py` still names any table that is added to the source without an entry in `config/data.txt`.


The ending of an inferred name says what part the value plays: `Step` is added to a variable again and again, `Offset` is
added to something else to give it, and `Limit` is what it is compared with. A table that ends in a RAM address without a
name gets a vague name, so naming the address in `config/ram.txt` improves every table that feeds it.

`tools/infer.py` follows each value read from a table until the code stores it, and names the table after the routine and
the place it goes: a hardware register, a named variable, or the X, Y, tile or attribute byte of a sprite tile. The result
is `config/inferred.txt`. These names say where the data goes, not what it means, and only cover the first use of each
value: a byte stored as both tile and attributes is named after the tile. A table in `config/data.txt` always wins.

Tables whose values don't reach a recognised place get a weaker name: `Limit` (compared with something), `Bits`, `Index`,
`Scratch` or `Value`. They count as documented in the progress figure, but say little about meaning.

Some tables are read from an address a few bytes before they start, because the index never begins at zero. The tracer
can't link those to their code; they were found by recording reads in an emulator.

## Where the names come from

Enemy names were assigned from the sprite ID each routine handles, cross-checked with a public list of sprite IDs
and with pictures of each sprite in the emulator.
Other versions take their names from matching code: first by following both programs in step, then by pairing routines
with the same instructions in the same order. What still differs is named by hand in `config/versions.txt`.

## To do

- Explain the last bytes with no known reader. `docs/unused.md` lists them.
- Settle the table names listed at the end of "Table names" in `docs/testing.md`, which our runs did not reach or did not show.
- Have a person listen to the sounds in `docs/sounds.md`; so far they have only been recorded and measured.
