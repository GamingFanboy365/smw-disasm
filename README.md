# Super Mario World disassembly

A byte-exact disassembly of *Super Mario World* (SNES, 1990) covering eight ROM images, with tools that
regenerate it and notes on how the versions differ and what they leave unused.

## Progress

<!-- progress -->
**USA version: 77.8% of the ROM identified**

`███████████████████░░░░░░` 77.8%

| Version | Identified | Code | Parsed assets | Jump tables | Free space | Referenced, format not documented | Unexplained | Named routines | Rebuilds exactly |
|---|---|---|---|---|---|---|---|---|---|
| J / JC | **78.1%** | 25.2% | 45.4% | 0.8% | 6.7% | 10.7% | 11.2% | 1076/1153 (93%) | yes |
| U / UC | **77.8%** | 25.2% | 45.6% | 0.8% | 6.2% | 10.8% | 11.4% | 1085/1159 (94%) | yes |
| E0 | **77.5%** | 25.2% | 45.6% | 0.8% | 5.9% | 10.8% | 11.7% | 1064/1155 (92%) | yes |
| E1 | **75.8%** | 25.2% | 45.6% | 0.8% | 4.3% | 10.8% | 13.3% | 1060/1153 (92%) | yes |
| SS | **76.1%** | 25.1% | 45.6% | 0.8% | 4.6% | 10.9% | 13.0% | 1077/1154 (93%) | yes |
| B | **75.3%** | 25.2% | 45.6% | 0.8% | 3.7% | 13.4% | 11.3% | 1034/1156 (89%) | yes |

**Sound program:** 100.0% of its 3,646 bytes are code or known tables; 61/61 routines named. Its bytes count as parsed assets above.
<!-- /progress -->

*Identified* means code reached from the hardware vectors (or listed as unreachable), data whose format the
tools parse completely, jump tables, and filler. *Named routines* is the better guide to how much is
**understood**: everything else is disassembled but still has an address for a name.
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
| `tools/trace.py` | Finds code by following control flow, tracking register widths |
| `tools/match.py` | Pairs the same code across versions, so a name given once applies everywhere |
| `tools/text.py` | Prints credits, cast, map names and messages, or compares them between versions |
| `tools/assets.py`, `tools/usage.py` | Parse graphics, levels and sound; report what levels never use |
| `tools/sound.py`, `tools/spc700.py` | Sound program: disassembler and assembler; parses songs and effects |
| `docs/versions.md` | Differences between versions |
| `docs/unused.md` | Unused code, rooms and objects |
| `docs/formats.md` | ROM map and data formats |
| `docs/notes.md` | Working notes, method, open questions |

## License

The tools, configuration and documentation here are released under CC0 (see `LICENSE`). That cannot cover the
game itself: *Super Mario World*, including its code and data, belongs to Nintendo. This is an unofficial project.
