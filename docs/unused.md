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

**Sprites.** A number counts as unused when no live level places it, in any version, and no code creates it. To settle
the second part, every instruction that writes a sprite number was read, including those that take it from a table, and
all 235 live levels were played twice with random input in the USA version while recording every sprite that appeared.
The pictures and behaviour below come from placing each one in a level in an emulator.

| ID | What it is | Placed in a level, it |
|---|---|---|
| `$12` | Empty: its routine returns at once | does nothing |
| `$1A` | Upright Piranha Plant; shares its main routine with the upside-down `$2A` | works, with the wrong graphics in the sets tried. Also in the unreferenced rooms above |
| `$36` | No working routine: its table entry points at the walking speeds of the Dry Bones (`01E41F`) | was not run |
| `$56`, `$58` | Rock platforms, moving sideways and up and down; same routine as `$55` and `$57` | works |
| `$5C` | Floating platform; same routine as `$5B` and `$5D` | appears, then drops out of view; the level tried has no water |
| `$5E` | Wide grassy platform that starts moving right when the player lands on it | works, graphics set not found. Also in the unreferenced rooms |
| `$69` | Empty: its routine returns at once | does nothing |
| `$7F` | Winged golden mushroom that flies away; gives the points or lives used for item chains | works |
| `$85` | The remains of an object the player could carry; see below | shows nothing |
| `$88` | Large winged cage drawn on layer 3, which can carry the player along | scrambles the background in the level tried. The player can stand in it, but the call that should carry him along was never made; see `docs/testing.md` |
| `$96` | One more Chargin' Chuck; same routine as `$91`-`$98` | walks up to and attacks the player |
| `$B5` | Fireball that shares its routine with the Podoboo `$33` | drops out of view; the level tried has no lava |
| `$CB` | Generator of Eeries (`$38`) | works |
| `$CE` | Generator of parachuting Goombas and Bob-ombs mixed; `$CC` and `$CD` are used | works |
| `$DF` | Shell made from sprite `$09`, the bouncing green winged Koopa | works, as a green shell |
| `$E4` | Group of twenty bats waiting along the ceiling, dropping one by one (cluster sprite `$08`) | works |
| `$E7`, `$EB`, `$EC`, `$ED` | Scroll commands that work; see below | yes |
| `$EE`, `$F0`, `$F1` | Scroll commands that are empty or incomplete; see below | yes, no effect or broken |

### Sprite `$85`

Its own routine (`01AD59`) is the set-up of the flying "?" blocks `$83` and `$84`, which only sets two variables. But two
places in the code for dropped and carried objects still name it, in every version:

- `019558`: when it is dropped it goes straight back to its normal state. Only the springboard (`$2F`) and the P-balloon
  (`$7D`) share that path.
- `01A1C0`: it is drawn as one 16x16 picture, tile `$47`.

The second is never reached as the game stands, because the sprite's attributes (`$167A`) lack the bit that marks objects with
a picture of their own. It is drawn as a shell instead. **Tested (USA):** with the state forced and the bit set, it appears, and
moves into the player's hands when set to "carried". Tile `$47` then shows pieces of unrelated pictures, so its own
picture seems to be gone. What the object was is unknown.

### The key, wings and P-balloon block in every fourth column

Extended object `$35` is a "?" block whose item depends on its column: key, wings, P-balloon. There are only three entries, so a block in the
fourth column reads the bytes after them and creates sprite `$09` in state `$A4`, which does not exist. In the emulator nothing appears and the
sprite slot stays taken. No level in the USA or Japanese version has the block in such a column.

### Scroll commands

A scroll command is a sprite entry whose first byte, divided by 4, is a setting. Each unused one was put in level 105
(USA version) with a header that lets the second layer move freely, and the camera was recorded while the player stood still.

| ID | What happens |
|---|---|
| `$E7` | The same as `$E8`, which levels do use: the screen scrolls by itself along a preset path. `$E8` has five settings, and no version's levels use settings 1 and 2, so paths 3, 4 and 5 of the seven in `ScrollPathStarts` are never seen |
| `$EB` | The second layer slides up (setting 0) or down (setting 1), picking up speed, and wraps around for ever |
| `$EC` | The first layer scrolls right by itself at half a pixel per frame. The second layer is held still |
| `$ED` | After a wait of about a second and a half, the second layer moves 144 pixels and stops. The code also makes it shake by a pixel late in the wait |
| `$EE` | Nothing. All its handlers are a bare `RTS` |
| `$F0` | Nothing. It is only handled as a second-layer command, but a sprite entry sets it as a first-layer one |
| `$F1` | Broken. Its set-up replaces the command with pairs of `$E9` and `$EC`, so its own routine (`05C32E`) is never selected. Settings 0, 1 and 3 did nothing; setting 2 threw the second layer far off its place |

Level 105 was not built for them, so its second layer looked wrong during some of these tests.

**Not unused after all.** These are never placed, but the game creates them:

| ID | Created by |
|---|---|
| `$0D`, `$14`, `$2D`, `$7D`, `$7E` | Seen while playing the live levels |
| `$45` | Directional coins, from block `$114` in levels 10B and 136 |
| `$6A` | Coin game cloud, from an egg Yoshi lays (`$18DA`) |
| `$71` | Super Koopa, from generator `$D3` in level 00D |
| `$79` | Growing vine, from block `$11A` in every third column |
| `$7C`, `$A1` | Princess Peach and the bowling ball, in the last battle |

The rest of this section was settled by building each number into a test level in an emulator (USA version) and reading
back which tiles it drew. The level data of all versions leaves out the same numbers.

**Extended objects.** `$02`-`$0F` are undefined: their table entries are 0. The others all draw something:

| ID | Tiles | What it is |
|---|---|---|
| `$10` | `01F` | Top half of the small door that only a small player can enter |
| `$15` | `027` | The same for the door that exists while a P-switch is active |
| `$12` | `024` | Invisible block that turns into note block `115` when hit |
| `$26`, `$27` | `115`, `116` | Note blocks that hold nothing; `116` reacts on all four sides |
| `$2E` | `129` | Turn block that holds nothing and becomes a used block |
| `$37`, `$38` | `127`, `128` | "?" blocks that release a green Koopa shell |
| `$39` | `12A` | Turn block hit from the sides. By its table entry it holds a feather, or a mushroom for a small player; not tried |
| `$13` | `042` | Ground tile |
| `$20`-`$22` | `048`, `036`, `037` | Single tiles that look like parts of the goal and midway gates |
| `$3B`, `$42`, `$43` | `1E0`, `1D8 1DA`, `1DB 1DC` | Ground edges with a slope |
| `$5F` | `077` | Fills a whole screen area with one background tile |
| `$66`, `$67` | `07A`-`081` | Background stairs, rising and falling |
| `$68`-`$6F` | `091 092 096 097 09A 09B 09F 0A0` | Single corner tiles of ground and bushes |
| `$70`, `$79`-`$7B` | `084 085`, `081`-`083` | Single tiles; what they show depends on the tileset |
| `$71` | `073`-`076`, `15C`-`160` | Box 3 tiles wide; it looks wrong in tilesets 0 and 3 |
| `$81` | `0C9 0CA` | Window, two tiles high |

**Standard objects for every tileset.**

| ID | Tiles | What it is |
|---|---|---|
| `$03` | `023` | Rectangle of invisible note blocks |
| `$07` | `003` | Rectangle of mud without a surface |
| `$16` | `02C` | Rectangle of a second kind of coin. Collecting one gives a coin. Extended object `$40` places the same tile and is used |

`$22`-`$2D` are undefined. They share a routine with the liquids `$18`-`$1B`, whose two tile tables have four entries each. Any
higher number reads past the end, so the "tiles" they draw are bytes of code.

**Objects that depend on the tileset.** Tilesets share five sets of `$2E`-`$3F`:

| Tilesets | Never placed | Undefined (as above) |
|---|---|---|
| 0, 7, C | `$3E`: vertical ground edge, tile `098` | `$2E`, `$2F` |
| 1 | | `$2E`-`$33` |
| 2, 6, 8 | `$36`: platform, tile `157`. `$37`: steep slope, shared with tileset 1. `$3B`: steep line guides, two tiles per step; its size byte must start with 0 or 1 or the game hangs. `$3E`, `$3F`: solid yellow bar with end caps, lying (`159`-`15B`) or standing (`15C`-`15E`) | `$2E`-`$31` |
| 3, 9, A, B, E | | `$2E`-`$33` |
| 4, 5, D | `$2F`: wavy vertical columns, tile `082` | |

**Level modes.** `$03`-`$07`, `$0D`, `$0F`, `$1E` and `$1F` are complete: each loaded and could be played. Layer 1 is
vertical in `$03`, `$04` and `$0D`, layer 2 in `$05` and `$06`, and both in `$07`. All but `$0D` and `$1E` build layer 2 from
objects. `$1E` and `$1F` swap which layers are on the main and sub screens, which tints the ground. `$12`-`$1D` are undefined: they have no screen layout, and the one tried (`$12`) did not load.

**Tilesets** `$0A` and `$0E` load and work. Both draw the same objects as tileset 3. `$0A` has the
graphics files of tileset 4; `$0E` has a mix no other tileset uses.
**Sprite graphics set** `$0F` works too, and only differs from the others in its last file, `14`.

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
| `05B363` | `Dead_ReadLevelFlag` | Reads bit Y of the flags at `$1F02`; in every version |
| `01C062` | `Dead_RaiseSprite` | Moves a sprite up 76 pixels; in every version |
| `049253`, `049667` (B) | `Dead_MapSpotDirections`, `Dead_OpenOppositePath` | Only in the US prototype. Map code that would test which directions are open, and open the way back |
| `00D27C` | `Dead_FollowPipeY` | Adds the player's change in height to the pipe timer |
| `01DF49` | `Dead_BonusBlockAnimate` | Two instructions jumped over; each bonus block would animate at a different time |
| `02AF29` | `Dead_RemoveScorePopup` | Clears a score popup |
| `02CE8C` | `Dead_WallSpringboardDraw` | Lets another bank draw the wall springboard |
| `03B857` | `Dead_DespawnOffscreenRange2` | One more entry to the despawn routine |
| `01D43E` | `Dead_EraseBossFireball` | Erases a boss fireball and returns; four bytes that had been taken for the end of a table |

## Sound

From `python3 tools/sound.py U`, which follows every song and effect the way the sound program does.

- **Command `$ED`** has a length but no routine: its table entry is 0. A routine that turns the `$EB`/`$EC` pitch slide
  off is still there at `$0E6D` (`Dead_PitchSlideOff`), with nothing leading to it. No song uses `$ED`.
- **Commands `$DF`, `$E5`, `$E6`, `$EA`, `$EB` and `$EE`** (vibrato off, tremolo on and off, vibrato fade-in, slide to a
  note, fine tune) have working routines, but no song uses them.
- **Level music** has five pieces nothing points to: three 16-byte patterns (`$1430`, `$1450`, `$1470`), whose tracks
  are used elsewhere, and two loose tracks (`$3790`, 20 bytes; `$439F`, 51 bytes).
- **Songs `$04` and `$0F`** in the level bank are the same as `$16` and `$10`, and song `$0C` in the credits bank stands
  alone. No request for any of them was found. `docs/sounds.md` lists what every song and effect is used for.
- **Effects** with no request found: `$1A` and `$1B` on port 0; `$0D` and `$14` on port 3. Port 3 `$0D` is the
  same data as `$0C`. The others work: `$1A` and `$1B` are short bursts of noise, `$14` is two runs of falling notes. This is a static search, so a request built in an unusual way could be missed.

## Data nothing reads

Found between routines in every version, unless noted. "Nothing" means no reader in the traced code.

- **Spare bit masks**: `00C0AA`, `00C460` (twice), `028000`, `02D4F2` and `04DCAE` repeat the list at `018000`. `00C063` is the same
  list inverted, `0589BE` has the masks in 16 bits and `0498FB` repeats the map's direction bits.
- **A blue palette** (`00B64C`): eight colours from blue to cyan, between two palettes that are used.
- **A grey palette** (`03AED8`): eight colours from black to white, low and high bytes apart, next to Bowser's drawing code.
- **Large digits** (`008C59`, `05DBD2`): the same list of tiles for halves of the status bar's large digits, twice.
- **Graphics pointers** (`00B882`): addresses of files `32` and `33`, beside code that has the first one built in.
- **Stomp sounds** (`01E2C8`), **four tile flips** (`028E7A`) and **sprite numbers** (`0195FC`): copies, or near copies, of used tables.
- **Scroll speed steps** (`05CB63`, `05CB7F`, `05CB9F`, `05CBA7`, `05CBBF`, 80 bytes): five tables hold up to eight copies of the steps for
  speeding up and slowing down, some of them four times as large. The code only uses the first copy in each.
- **Spare `RTS`**: ten in nine places, such as `01B851`, `01CCEA` and `02CDC4`.

These match a table that is in use, usually the one right beside them, so they are probably earlier or spare settings:

| Address | Bytes | What it looks like |
|---|---|---|
| `009875` | `01 00 FF FF 40 00 C0 01` | Turning steps of +1 and -1 and stops at angle `$040` and `$1C0`: a platform tilting 45 degrees each way. The tilting platform in Iggy's and Larry's rooms has the same kind of table with stops at `$018`, `$1E7`, `$028` and `$1D7`, so it leans much less |
| `01FAD5` | `00 FC F8 F8 F8 F8 F8 F8` | Sliding speeds for the boss on that platform. Gentler than the ones in use, and zero on level ground |
| `0192C1` | `FE 02 FF 00` | Conveyor belt steps for enemies: two pixels a step, where the table after it has one |
| `01F2FF` | `20 E0` | A speed for things Yoshi spits out, between the two in use (`$30` and `$10`) |
| `02C799` | `F0 10` | How fast the player bounces off a Chuck: half of the speed in use, in the other direction |
| `0CA8D1` | `00 10 20 30 40 50 60` | Seven steps of 16 beside the code for the seven eggs of the ending |

Single bytes after the end markers of three sound blocks (`03FDCE`, `0EF0DB`, `0FEF7C`) are not part of the data: loading stops before
them. The second one differs between versions (`E0` or `98`) although the sound data before it is the same.

These 27 bytes fit something the game uses. The fit comes from their values and their place; no code confirms it:

| Address | Bytes | What it fits |
|---|---|---|
| `008AC4` | `00 00 00 01 FF FF 00 10 F0` | Steps for none, right and left on the D-pad, slow (0, 1, -1) and fast (0, 16, -16). `DebugMoveSteps`, the developers' free movement, has the same order and the same slow and fast halves. It is beside the code that rotates and scales the background, so it may have adjusted that by hand |
| `02CDC5` | `00 07 F9 00 01 FF` | The same layout: 0, 7, -7 and 0, 1, -1. What it moved is unknown |
| `02919D` | `01 00` | The opposite of each ON/OFF switch state. The routine just above flips the switch with an instruction instead |
| `00DB15` | `08 F8` | The speeds for climbing in water, in front of the climbing code. `NetClimbSpeeds` holds them now |
| `01F873` | `08 F8` | The same as `ChaseSpeedLimits`, the speed limit of the ghosts that follow the player, a few routines further on |
| `01FAB4` | `FF 01`, `00 80` | The same as two Koopaling tables, `WallWalkerSideSteps` and `KoopalingFlipBits`. It sits beside the Koopaling code |
| `01EBBA` | `20 E0` | The same as the spare spitting speed at `01F2FF`, also among Yoshi's tables |

No known use, 47 bytes, the same in every version. The remarks are guesses from the shape and the place:

| Address | Bytes | Remark |
|---|---|---|
| `009A4E` | `FF 01 18 30` | Beside the boss room code. Steps of -1 and 1, then two limits? |
| `00D0AE` | `7C 00 80 00 00 06 00 01` | Four 16-bit numbers, `$007C $0080 $0600 $0100`, between throwing fireballs and losing a life |
| `019910` | `F0 EE EC` | Beside the code for thrown sprites. Three small negative numbers |
| `01AB6A` | `0C FC EC DC CC` | 12, -4, -20, -36, -52: each 16 less than the one before, like the heights of five stacked blocks |
| `01BA95` | `30 54` | Beside the net door, which is sprite `$54` |
| `01E421` | `02 03`, then `04` eight times | Looks like animation frames that end on the last one. It follows the walking speeds of the Dry Bones, where the entry for the missing sprite `$36` also points |
| `01EBB6` | `01 00 FF 00` | Among Yoshi's tables. 1 and 255 in 16 bits, or 1 and -1 with a 0 after each |
| `01EBBC` | `0A 0E` | Also there |
| `01FAB8` | `60 A0 40 D0 D8 C0 C8 0C F4` | The rest of the Koopaling group. Three times or positions, four upward speeds and a pair of 12 and -12? |

Both groups were checked in four ways, and none found a reader: no instruction names an address in them, and those that name one up to
ten bytes in front (`SineStart`, `DryBonesXSpeeds`, `LakituAcceleration`) read the table that starts there; no other data in the same bank holds a pointer to them; they are the same in all six versions, so no version still uses them differently; and in the
emulator recordings only bulk copies that ran through whole banks, code included, ever touched them. They can't be tested further, because
nothing happens when they change.

## Stray bytes in free space

The empty parts of the Japanese and USA versions are clean. In E1 and SS (and a little in E0) the same places hold rows
of 32 bytes, alternately `$00` and `$FF`, with single bits flipped here and there: about 9,800 bytes in E1 and 8,100 in SS
are not part of a clean run. Nothing refers to them and they form no format the tools know. Their origin is unknown; memory
that was never written before the ROM image was saved would look like this. The source marks them as leftovers.

## Leftovers from another game

About 7.5 KB of the areas that are filler in the USA version hold real data in the prototype. SS and E1 have only sparse
noise there. Nothing in this game uses any of it. The code is listed in [leftover_code.asm](leftover_code.asm), made by
`tools/leftovers.py`: 3,756 bytes of instructions and 860 bytes of tables, in eight pieces that are cut off at both ends.

It is an early *The Legend of Zelda: A Link to the Past*. It keeps the player's position, his state, the dungeon number and the
enemy tables at the addresses the finished game is documented to use, and what the code does fits that game:

| Place | What it does |
|---|---|
| `03E05C` | The dungeon map screen: 5 by 5 rooms a floor, each in four quarters that show up once visited; a blinking marker; dots placed from a list |
| `058E1A` | Shared enemy routines: which side the player is on, movement, knockback, position on screen |
| `06C964` | An enemy that throws its own head (below), then the start of another walking enemy |
| `07A17A` | The player: jumping up a ledge, sliding round corners, walls, ice and moving floors. A jump that ends in deep water starts swimming |
| `07C21A` | Pushing the player out of a block |
| `03D6D9`, `06A5BC`, `0780ED` | Scraps of 39, 68 and 19 bytes; the first copies 200 bytes to a buffer |

**The head thrower.** The object it throws is drawn with the tiles of the enemy's own head: front, side, back, side. While
it is in the air, the body is drawn without a head. The head first steers towards the player; when its timer runs out it steers back to its
thrower, which catches it and puts it on again. A hit with the sword turns the head round. The finished game has a Stalfos that throws its
skull, but there the skull is described as flying off instead of coming back. All this comes from reading the code. It can't be run,
because many of the routines it calls are missing.

Other pieces, not studied further:

- `0EF0F4`-`0EFCAF`: a font with hiragana, brackets and digits.
- `04A175`, `0BFD52`, `0CB66F`, `0CD86F`: lists of 16-bit numbers that would fit map or tile layouts.
- `0DC620`, `0DD282`, `0DF08A`: short records ending in `FF FF`, and pointers to them. Room layouts would fit.
