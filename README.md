# Super Mario World disassembly

A byte-exact disassembly of *Super Mario World* (SNES, 1990) covering eight ROM images, with tools that
regenerate it and notes on how the versions differ and what they leave unused.

## Progress

<!-- progress -->
**USA version: 100.00% accounted for, 99.97% purpose known**

`█████████████████████████` 100.00% accounted for

`████████████████████████░` 99.97% purpose known

| Version | Accounted for | Purpose known | Code | Parsed assets | Jump tables | Documented tables | Free space | Leftovers in free space | Purpose only likely | No known use | Named routines | Rebuilds exactly |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| J / JC | **100.00%** | **99.97%** | 25.4% | 58.7% | 0.8% | 9.3% | 5.8% | 0.0% | 58 bytes | 47 bytes | 1166/1166 (100%) | yes |
| U / UC | **100.00%** | **99.97%** | 25.4% | 59.1% | 0.8% | 9.4% | 5.3% | 0.0% | 58 bytes | 47 bytes | 1167/1167 (100%) | yes |
| E0 | **100.00%** | **99.97%** | 25.4% | 59.1% | 0.8% | 9.4% | 5.1% | 0.1% | 58 bytes | 47 bytes | 1164/1164 (100%) | yes |
| E1 | **100.00%** | **99.97%** | 25.4% | 59.2% | 0.8% | 9.4% | 3.5% | 1.7% | 58 bytes | 47 bytes | 1164/1164 (100%) | yes |
| SS | **100.00%** | **99.97%** | 25.3% | 59.1% | 0.8% | 9.5% | 4.1% | 1.2% | 58 bytes | 47 bytes | 1162/1162 (100%) | yes |
| B | **100.00%** | **99.97%** | 25.4% | 59.2% | 0.8% | 9.4% | 2.9% | 2.3% | 58 bytes | 47 bytes | 1169/1169 (100%) | yes |

385 of the USA bytes counted as documented tables are spare data that nothing reads (`Unused_` in the source).

**Sound program:** 100.0% of its 3,646 bytes are code or known tables; 61/61 routines named. Its bytes count as parsed assets above.
<!-- /progress -->

*Accounted for* means that each byte is code, data in a known format, a table named in `config/data.txt`, filler, a leftover in an empty
place, or listed in `docs/unused.md` as having no known use. It does not mean that every byte is understood.

*Purpose known* leaves out the bytes with no known use, and spare tables whose purpose is only likely. Nothing in the game reads either kind.
Stray bytes in empty places count as known, because they are not part of the game; where they came from is mostly unknown.

Both figures are rounded down. Names come from reading the code; `docs/testing.md` says how they were tested in an emulator and which never ran.
Refresh with `python3 tools/progress.py`.

## Versions

| Key | Version | SHA-1 |
|---|---|---|
| J | Japan | `f977afabf24ed269d86366209a460450bbc37e76` |
| JC | Japan, digital re-releases | `84db8080746ed75b9174ffb59028ccd1fb9f4918` |
| U | USA | `6b47bb75d16514b6a476aa0c73a683a2a4c18765` |
| UC | USA/Europe, digital re-releases | `50a2312099ae7cdf7140e6e66ac0e0a44b9e4779` |
| E0 | Europe | `56265120a74b55260ff7cacc00da1f21cbcb64f4` |
| E1 | Europe, Rev 1 | `46bf36be1c3a2ce9de7581323370bd2d891ad5a1` |
| SS | Nintendo Super System (arcade) | `06a6efc246c6fdb83efab1d402d61d2179a84494` |
| B | US localization prototype, 25 October 1990 | `6899b80730135075c71f42a0082591d1343f0305` |

JC and UC differ from J and U by six bytes, so they share a source tree and are built with `-D REISSUE`.

## Building

You need Python 3, [cc65](https://cc65.github.io/) (`ca65` and `ld65`) and your own dumps. No ROM is included.

```bash
python3 tools/import_roms.py /folder/with/your/dumps
```

```bash
python3 tools/build.py
```

`build.py` assembles every version you have and compares the result with the original by SHA-1.
Graphics, levels, music and sound effects are pulled from your dump at build time.

## Layout

| Path | Contents |
|---|---|
| `src/<version>/bank_XX.asm` | Generated source, one file per 32 KB bank |
| `src/sound/` | Generated source of the sound program (SPC700), one file per distinct program |
| `config/` | Names, comments, RAM and register labels. **Edit these**, not `src/` |
| `tools/disasm.py` | Regenerates `src/` |
| `tools/infer.py` | Names tables after the routine that reads them and where the data goes |
| `tools/trace.py` | Finds code by following control flow, tracking register widths |
| `tools/match.py` | Pairs the same code across versions, so a name given once applies everywhere |
| `tools/compare.py` | Lists every instruction and table that differs between two versions |
| `tools/compare_assets.py` | The same for what levels, graphics and other assets contain, wherever they sit |
| `tools/leftovers.py` | Lists the code of another game left in the prototype |
| `tools/text.py` | Prints credits, cast, map names and messages, or compares them between versions |
| `tools/assets.py`, `tools/usage.py` | Parse graphics, levels and sound; report what levels never use |
| `tools/sound.py`, `tools/spc700.py` | Sound program: disassembler and assembler; parses songs and effects |
| `docs/versions.md` | Differences between versions |
| `docs/unused.md` | Unused code, rooms and objects |
| `docs/leftover_code.asm` | Code of an early *A Link to the Past* found in the US prototype |
| `docs/formats.md` | ROM map and data formats |
| `docs/notes.md` | Working notes, method, open questions |
| `docs/sounds.md` | What every song and sound effect is used for |
| `docs/testing.md` | How the routine and table names were tested, and what never ran |

## License

The tools, configuration and documentation here are released under CC0 (see `LICENSE`). That cannot cover the
game itself: *Super Mario World*, including its code and data, belongs to Nintendo. This is an unofficial project.
