# Unused content

Addresses are for the USA version. Items marked **tested** were run in an emulator.

## Developer controls

These are compiled into the game but jumped over by an unconditional branch. The prototype (B) shows how they worked.

| Address | Name in source | What it does | Present in |
|---|---|---|---|
| `00C578` | `Dead_PowerupCycle` | Up+Select: next power-up. **Tested** in B | J U SS, active in B |
| `00CC86` | `Dead_FreeMovement` | L+A once: flight always charged. Twice: move anywhere with the D-pad, Y for speed. **Tested** in B | J U SS, active in B |
| `04824D` | `Dead_MapYoshiCycle` | Select on the map: none → 4 → 6 → 8 → 10. **Tested** in B | all, active in B |
| `00A274` | `Dead_ExitAsBeaten` | Start+Select finishes the level; hold A or B for the secret exit | all but SS, active in B |
| `00A249` | `Dead_FrameAdvance` | While paused, on controller 2: hold B to run one frame in 16, press Y to step one frame. **Tested** by removing the branch in a copy of B | all, inactive in B too |
| `049138` | `Dead_StarWarpAnywhere` | Star-warp check for map tiles `$00` and `$56` | all, inactive in B too |

The castle-scene repeat at `00950A` is also present everywhere but masked off with `and #$00`.
The same button presses did nothing in J, U, E0, E1 and SS when tested.

## Rooms

Nineteen pieces of level data have no pointer of any kind. They are byte-identical in every version.
The descriptions come from loading them in a patched copy of the prototype.

| Layer 1 | Layer 2 | Sprites | Description |
|---|---|---|---|
| `068063` | | `07C300` | Open-air level with a grassy orange platform. Its sprite list has the unused floating platform `$5E` |
| `0680BD` | | `07C30E` | Mushroom platforms and pipes. Fourteen scale platforms (`$8F`) placed one by one, and two upright Piranha Plants (`$1A`), an enemy no finished level uses |
| `068138` | | | Boss test corridor: nine doors under names spelled in coins, leading to rooms 19B down to 193 |
| `0682EB` | `068264` | `07C375` | Full cave level over lava, with a moving second layer, Buzzy Beetles and a football-kicking Chuck |
| `06839C` | | `07C39B` | One stone block with two small and two large sparks circling it, for testing wall-following |
| `0683AB` | `068501` | `07C3A9` | Early version of level 01A (Wendy's Castle). Objects are 59% the same in layer 1, 71% in layer 2, with more saws |
| `06853D` | | | Flat ground and a pipe |
| `068675` | | | Ghost house exit. Its four objects match level 0C4 |
| `078060` | | | Ghost house exit, nine objects. Not viewed: did not load in our test |
| `078081` | | | Three objects, probably a second layer for the one above. Not viewed |
| | | `07C3FD`, `07C402` | Two lone goal gates (`$7B`) |

Which sprite list belongs to which layout is inferred from their order and fit.

**Looks unused but is not.** Seven more pieces at `078000`-`07809E` are entrance scenes, and ten are Chocolate
Island 2 rooms picked during play. Neither group is in the main level tables.

### Unused level slots

277 of the 512 level numbers point at one placeholder, `068000`.

### Map level name "#2 MORTON'S PLAINS"

The map gives this name to slots `17` and `19` (`04A12A`, `04A12E`). Each slot number occurs once on the map grid. Slot
`17` loads the same level and sprites as Donut Plains 1 (`15`); slot `19` loads the placeholder. Neither has a level of
its own, so this looks like a leftover. The Japanese version leaves both slots without a name, so the text was added with
the English names.

**The player cannot walk to either spot.** They are on the main map at tiles (5, 23) and (3, 25), south-west of Donut
Plains. This is the same in all six base versions:

- Slot `19` has nothing but empty tiles around it. Slot `17` has two decorative tiles (`$A6`, `$87`) beside it, which are
  not path tiles.
- No event changes either spot, no pipe, star or submap crossing leads to one, and neither opens any direction.
- **Tested (USA):** with the player placed on each spot in an emulator and every direction unlocked, none of the four
  directions moves them. The same test on slot `15` does. Pressing A on the spots does load levels `17` and `19`.

## Never placed in a level

From `tools/usage.py`, which counts every live level, the entrance scenes and the Chocolate Island 2 rooms.

**Sprites.** These are neither placed nor created with a constant ID in code. IDs created through a table or
variable were not ruled out, so this is a candidate list:
`0D 12 14 1A 2D 36 45 56 58 5C 5E 69 6A 71 79 7C 7D 7E 7F 85 88 96 A1 B5 CB CE DF E4 E7 EB EC ED EE F0 F1`

- `$36` has no working handler: its table entry points at `01E41F`, inside a data table.
- `$1A` and `$5E` appear only in the unreferenced rooms above.
- `$96` shares its handler with the Chargin' Chucks `$91`-`$98`; `$56` and `$58` share one with `$55` and `$57`.

**Level modes:** `03-07 0D 0F 12-1F`, although several of these have complete loaders.
**Tilesets:** `0A 0E`. **Sprite graphics set:** `0F`.
**Standard objects:** `03 07 16 22-2D`.
**Extended objects:** `02-0F 10 12 13 15 20-22 26 27 2E 37-39 3B 42 43 5F 66-71 79-7B 81`.
Many of the numbers in these lists may be undefined rather than cut.

## Unreachable code

No static path reaches these. See `config/dead_code.txt` for the full list.

| Address | Name | Purpose |
|---|---|---|
| `028BB9` | `Dead_MusicNotes` | Would create minor sprite `$0B` on both sides of the player; sits behind an `RTS` |
| `00FC23` | `Dead_YoshiFetch` | Moves a Yoshi to the left screen edge, level with the player |
| `00FA10` | `Dead_ClearAllSprites` | Clears all twelve sprite slots |
| `02B9A4` | `Dead_ChangeBlock` | Changes the block at a sprite's position |
| `02D0EA` | `Dead_ReadBlockAhead` | Reads the block next to a sprite; the live entry above jumps over it |
| `05BD7B`, `05C1AE` | `Dead_ScrollSetup`, `Dead_ScrollRun` | A layer 2 scroll routine and its set-up |
| `049E9B` | `Dead_HexToDecimal` | Number conversion |

## Sound

From `python3 tools/sound.py U`, which follows every song and effect the way the sound program does.

- **Command `$ED`** has a length but no routine: its table entry is 0. A routine that turns the `$EB`/`$EC` pitch slide
  off is still there at `$0E6D` (`Dead_PitchSlideOff`), with nothing leading to it. No song uses `$ED`.
- **Commands `$DF`, `$E5`, `$E6`, `$EA`, `$EB` and `$EE`** (vibrato off, tremolo on and off, vibrato fade-in, slide to a
  note, fine tune) have working routines, but no song uses them.
- **Level music** has five pieces nothing points to: three 16-byte patterns (`$1430`, `$1450`, `$1470`), whose tracks
  are used elsewhere, and two loose tracks (`$3790`, 20 bytes; `$439F`, 51 bytes).
- **Song `$0F`** in the level bank is the same as `$0E`, and no request for it was found.
- **Effects** with no request found: `$1A` and `$1B` on port 0; `$0D` and `$14` on port 3. Port 3 `$0D` is the
  same data as `$0C`. This is a static search, so a request built in an unusual way could be missed.

## Leftovers from another game

About 7.5 KB of the areas that are filler in the USA version hold real data in the prototype, in 15 places. The
largest are `06C963` (1,693 bytes), `07A178` (1,160) and `03E05C` (932). It is 65816 code using memory addresses this
game does not use that way, such as `$0DD0`-`$0F50` as sprite tables. It has been identified elsewhere as an early
*The Legend of Zelda: A Link to the Past*, and our reading of the code fits. SS and E1 have only sparse noise there.
