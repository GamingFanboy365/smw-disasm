# Version differences

Addresses are USA addresses unless marked. Found by walking two versions in lockstep (`tools/match.py`) and by
comparing unpacked assets. "Tested" means confirmed by running the ROMs in an emulator. `python3 tools/compare.py J` prints the complete list of
changed instructions and tables for a version; every line of it was read for these notes.

## Overview

Build order suggested by the contents: **J → B → U → E0 / SS / E1**. B has some of the changes made for the USA
but not all, and its sound program is byte-identical to Japan's.

| | J | B | U | SS | E0 | E1 |
|---|---|---|---|---|---|---|
| Sound program | A | A | B | B | B | B |
| Back-reference byte order in packed graphics | low first | high first | high first | high first | high first | low first |
| Developer controls | skipped | **active** | skipped | skipped | partly deleted | partly deleted |
| Saving | yes | yes | yes | **no** | yes | yes |
| Visible lines | 224 | 224 | 224 | 224 | 224 | 239 |

## Japan → USA

**Levels.** Seven layer 1 layouts and one sprite list differ:

| Level | Change in the USA version |
|---|---|
| 009 Donut Plains 2 | One yellow ! block more (extended object `$8E`), on the second screen |
| 013, 0ED Donut Secret House | The brick wall at the right end of both rooms is 16 blocks thick instead of 10. In Japan, scrolling right with R shows a gap behind it. **Tested**. Levels 0EC, 0EE and 0F2 use the same two layouts |
| 11A Vanilla Dome 1 | A turn block on the fifth screen became a turn block that holds a power-up: by the block tables a feather, or a mushroom for a small player (extended object `$29`) |
| 11C Lemmy's Castle | Time limit raised from 300 to 400. **Tested** |
| 023 Chocolate Island 3 | Two arrow signs added near the end (extended object `$86`, screen `12`) |
| 125 Funky | Six berries changed from the ordinary kind (block `045`) to the kind that adds 20 to the timer when Yoshi eats it (`047`), making nine instead of three; the coin lettering at the end rearranged. **Tested** (blocks) |
| 0F7 Sunken Ghost Ship | Three more sprites (`$78`, 1-Up mushrooms) |

All 512 slots were compared: header, objects, sprites, main entrance and secondary entrance. The other 501 are the same, and no entrance differs in
any version. The yellow ! block, signs, turn block, wall, berries and lettering were also compared in the loaded levels.

**Graphics.** Eight files differ once unpacked. The others hold the same pictures in every version but Europe Rev 1.

| File | Tiles changed | Change from Japan to the USA |
|---|---|---|
| 08 | 8 | Sign on Yoshi's House: ヨッシー → YOSHI |
| 0D | 63 | Letters of the ending text: kana → lower-case alphabet |
| 10 | 4 | Flashing sign at Bowser's castle on the map (map sprite `08`): KOOPA → BOWSER |
| 27 | 12 | Wooden sign in the Reznor fight: BUI BUI, their Japanese name → REZNOR |
| 28 | 56 | Status bar and menu letters; the shadow of the title logo |
| 29 | 92 | Menu words, the ★96 mark, and the title logo |
| 2A | 102 | Message box letters: kana → a bold alphabet |
| 2B | 19 | A few leftover characters became title screen lettering |

`python3 tools/compare_assets.py J` prints the full list of changed level parts and tiles.

**Unchanged.** All 17 level backgrounds, the map (grid, background, events, paths, pipes), the player graphics, the level
entrances and nearly all tile definitions are the same in every version.

**Screens.** The castle-scene text and several other stripe images differ, as expected of translated text.

**Sprites.** Yoshi can catch and swallow dolphins (IDs `41`-`43`) in Japan only. **Tested** in all six. Bit 0 of `SpriteAttributes5` makes his tongue bounce off
(`YoshiTongueHit`); it is clear for them in Japan (`$8C`) and set in every other version (`$8D`).

**Code.**
- Re-entering a beaten castle by holding L+R (`049141`) is absent from the Japanese version, and from the prototype. **Tested** in all six.
- After a Game Over, Japan clears three lists with one bit per level: all five dragon coins (`$1F2F`), the hidden 1-Up (`$1F3C`) and the moon
  (`$1FEE`). Every other version has `stz $0006,x` in place of `stz $1F3C,x` (`00977C`), so a hidden 1-Up already collected stays gone. It looks
  like a mistake, as nothing needs `$0006` cleared there. **Tested** in all six.
- Passing the goal switches off a running enemy generator (`$18B9`, cleared at `00FA89`) in every version but Japan's, where it stays on.
  **Tested**: with a generator set by hand, it was still on after the goal tape in Japan and off in the other five.
- A save file with all 96 exits is shown as ★96 in the file menu (`009D6C`), but as a plain 96 in Japan. **Tested** in J, B, U and E0. Europe Rev 1 drops the star again.
- Castle scenes print eight blocks of text, one every 32 frames, but only four in Japan (`0CD5C9`): 255 frames against 128. **Tested**.
- The CONTINUE/END window on the map is wider (`MapMenuWindowTargets`: `$68` against `$48`), to fit the longer words.
- The map code that decides whether to restart the music after a castle scene also checks if the level was already beaten (`048DF0`). Japan and the
  prototype lack the check, as they lack the L+R re-entry that makes it matter.
- The file menu is one row lower in Japan and the prototype, whose title screens say © 1990 instead of © 1990, 1991.
- Message boxes: Japan writes two tile rows per line of text, for the marks above kana (`05B1EC`-`05B22C`).
  Its text format is therefore different, not just its contents.
- Map level names are drawn by different code for the same reason (`049D0D`-`049D21`).
- The Japanese intro and Switch Palace messages use a different dismissal check around `05B13A`-`05B186`.
- About a hundred table reads use a four-byte `long,x` instruction in Japan and a three-byte `abs,x` in the USA.
  This changes size and speed, not behaviour, and shifts many addresses.
- The sound program is 24 bytes longer in J and B: a warm-start check. It looks for `$5A`, `$A5` at `$04FF`, `$04FE` in sound
  RAM and, if they are there, skips clearing `$0200`-`$03FF`; it then writes them. The other versions always clear. All three music banks are identical in every version.

**Map level names.** Now readable with `python3 tools/text.py J`. English glosses here are literal.

| Slot | Japan | USA |
|---|---|---|
| 25, 07, 40, 0E, 20, 1A, 34 | the area name + のしろ ("castle") | numbered and named after a boss: #1 IGGY'S CASTLE ... #7 LARRY'S CASTLE |
| 08, 14, 3F, 45 | the area name + the switch colour, e.g. かっぱやま きいろスイッチ ("Kappa Mountain, yellow switch") | YELLOW SWITCH PALACE, with no area |
| 03 | ドーナツへいやのうらみち ("back road of the Donut Plains") | TOP SECRET AREA |
| 10 | せんべいやま コース1 ("Rice Cracker Mountain, course 1") | COOKIE MOUNTAIN |
| 18 | ラムネかいこうのちんぼつせん ("sunken ship of the Ramune Trench") | SUNKEN GHOST SHIP |
| 31, 32 | クッパのしろいりぐち / うらぐち ("Bowser's castle, entrance / back entrance") | FRONT DOOR / BACK DOOR |
| 54, 56, 58, 59, 5A | ネイティブスター ("Native Star") コース1-5 | STAR WORLD 1-5 |
| 4E, 4F | おたのしみ コース ("fun course"), both | GNARLY, TUBULAR |
| 50, 51 | マリオスタッフもビックリ コース ("even the Mario staff are amazed"), both | WAY COOL, AWESOME |
| 4B, 4C | スペシャリストのためのコース ("course for specialists"), both | MONDO, GROOVY |
| 49, 4A | チャンピオンシップのコース ("championship course"), both | FUNKY, OUTRAGEOUS |
| 17, 19 | blank | #2 MORTON'S PLAINS (see `unused.md`) |

So the eight Special Zone levels share four names in Japan, and no castle is named after its boss.

**Message boxes.** Same 25 messages in the same order, four lines of 18 letters instead of eight. Differences in content:

| Message | Japan | USA |
|---|---|---|
| 0A, 0B, 15 | Buttons by colour: green or blue to run, yellow to jump, red to spin jump | Buttons by letter |
| 12 | Beat "this castle's Koopa kid" by knocking them into the lava; no name given | Names Iggy Koopa |
| 15 | Also says that the red button gets you off Yoshi | Spin jump only |
| 16 | The note is signed "Super Dragon Yoshi" | Ends with two special tiles instead of a name |
| 17 | Sends you to かっぱやま ("Kappa Mountain") by name | Gives directions: west, then north |

The prototype (B) also names buttons by colour, as Japan does. Both Japanese releases have identical messages.

**Credits** (`0C95C7`). The people are the same except that DAYV BROOKS is added at the end of the special thanks
in every version but Japan's. Several titles were reworded:

| Japan | USA, Europe, SS, B |
|---|---|
| TOTAL DIRECTOR | MAIN DIRECTOR |
| COURSE DIRECTOR | AREA DIRECTOR |
| PLAYER AND SYSTEM PROGRAMER | MARIO AND SYSTEM PROGRAMMER |
| OBJECT / MAP PROGRAMER | OBJECT / MAP PROGRAMMER |
| BACK GROUND PROGRAMER | BACKGROUND PROGRAMMER |
| COURSE EDITOR | AREA DATA INPUT |
| C.G.DESIGNER | CHARACTER GRAPHIC DESIGNER |

**Cast names** (`0DF300`). Both use Latin letters. The names on each page, in the order they are stored:

| Page | Japan | USA |
|---|---|---|
| 0 | FISHING JUGEM, PARA BOM, PARA KURI, JUGEM, TOGEZO, HANACHAN, BOMHEI | FISHIN'LAKITU, PARA-BOMB, PARA-GOOMBA, LAKITU, SPINY, WIGGLER, BOB-OMB |
| 1 | APPARE, MANTOGAME, BUL, P-PAKKUN, PONKEY | AMAZING FLYIN' HAMMER BROTHER, SUPER KOOPA, CHARGIN' CHUCK, JUMPING PIRHANA PLANT, VOLCANO LOTUS |
| 2 | K.K., CHOROPOO, SANBO, KILLER | SUMO BROTHER, MONTY MOLE, POKEY, BULLET BILL |
| 3 | DORABON, INDY, MAGNUM KILLER | REX, MEGA MOLE, BANZAI BILL |
| 4 | RAITA, CHIBI RAITA, NOKO NOKO | DINO-RHINO, DINO-TORCH, KOOPAS |
| 5 | TOGEMET, BASA BASA, MET, UNBABA | SPIKE TOP, SWOOPERS, BUZZY BEETLE, BLARGG |
| 6 | BUKU BUKU, UNIRA, FUGUMANNEN, TORPEDO, GOOSKA | BLURPS, URCHIN, PORCU-PUFFER, TORPEDO TED, RIP VAN FISH |
| 7 | SPOOK, TELESA, ATOMIC TELESA, TELESAULS | FISHIN'BOO, THE BIG "BOO", EERIES |
| 8 | KESERAN, HONE MET, KARON, DOSUN, COTON, PASARAN | LIL SPARKY, BONY BEETLE, DRY BONES, THWOMP, THWIMP, HOTHEAD |
| 9 | GARI GARI, GURU GURU, FISH BONE | GRINDER, BALL'N'CHAIN, FISHBONE |
| 10 | BUIBUI | REZNOR |
| 11 | MEKA KOOPA | MECHAKOOPAS |
| 12 | MORTON, ROY, LEMMY, WENDY, IGGY, LARRY, LUDWIG, KOOPA | The same first names, each with a surname; KOOPA becomes BOWSER |

**Names after Funky** (`0DFE49`, **tested** in U and J). Beating Funky, in the Special Zone, sets bit 7 of `$1EEB`. From
then on every version swaps in graphics file `31` and draws some enemies differently. Every version but Japan's also
changes three names on the cast screens, through the pointers at `0CADDC`; Japan's code has no such step.

| Page | Before | After |
|---|---|---|
| 1 | JUMPING PIRHANA PLANT | JUMPING PUMPKIN PLANT |
| 2 | BULLET BILL | PIDGIT BILL |
| 4 | KOOPAS | MASK KOOPAS |

"PIRHANA" is spelled that way in all versions but Japan's. The USA text has no plain BOO on page 7, though the Japanese
page lists TELESA separately from ATOMIC TELESA.

## USA → prototype (B)


A US build with the developer controls left on. Five spots differ from retail code:

| Address | Retail | Prototype | Effect |
|---|---|---|---|
| `00C576` | `bra` | `beq` | Up+Select cycles the power-up. **Tested** |
| `00CC84` | `bra` | `beq` | L+A cycles free movement. **Tested** |
| `04824B` | `bra` | `beq` | Select on the map cycles Yoshi. **Tested** |
| `00950A` | `and #$00` | `and #$30` | L+R after a castle scene repeats it, with Up for the next one |
| `008E6B` | `jsl KillPlayer` | four `nop`s | Running out of time does not kill the player. **Tested** |

In addition, the test that restricts Start+Select to beaten levels is overwritten with `nop`s (`00A267`), as is the
branch around the choice of exit (`00A272`). **Tested**: Start+Select leaves a level that has not been beaten.

Levels 11A, 11C, 023 and 0F7 already match the USA version; 009, 013, 0ED and 125 are still as in Japan (125 has
the new berries but the old lettering). Files 10 and 27 also match the USA version, so the signs already say
BOWSER and REZNOR. Files 08, 0D and 28-2B match neither version: the YOSHI sign has plain, thin letters without an outline (8 tiles), one letter of the
ending text differs, the message box alphabet is thin, and the title logo still has Japan's shadow.

**Text.** Credits, map level names and most messages are the same. The changes:

- Three messages name buttons by colour: "Green Button" for Y, "Blue or Green Button" for X or Y, "Red Button" for A.
- The shell message has no "POINT OF ADVICE" heading.
- The Switch Palace messages end "be saved also." rather than "also be saved."
- The cast page has no "THE BIG BOO".
- One full stop is missing after "controller", and a few lines are spaced differently.

Its padding is not blank: see [unused.md](unused.md#leftovers-from-another-game).

## USA → Europe (E0)

No level, graphics, sound or text changes. (E1's text is the same too.) The work is a conversion to 50 Hz:

- Player acceleration values are scaled by about 1.25 (for example `$0100` → `$0140`, `$0400` → `$0500`), and
  slower-than-one-pixel movement now goes through the hardware multiplier (`00DC51`).
- The player's table speeds are 25% higher per frame: 20, 36 and 48 become 25, 45 and 60 (`PlayerTopSpeed`). Speeding up
  and slowing down are raised too. Thrown items go from 46 and 52 to 55 and 62.
- The run meter fills at the same 2 per frame but is full at 64 instead of 112 (`UpdateRunMeterBy`), so full speed comes after 32 frames instead
  of 56. That is 0.64 s against 0.93 s, much more than the 50 Hz change needs. E1 corrects it: full at 104, 3 per frame, 35 frames (0.70 s). **Tested**.
- The item that changes shape (sprite `$81`) does so every 32 frames instead of 64 (`01C321`), which is faster even in real time. **Tested**.
- The part of a triangle block that launches Yoshi or starts a wall run is 9 pixels wide instead of 8 (`00F01B`), which suits the higher speed.
- Peach's message prints a letter every 5 frames instead of 8 (`PeachMessageDelays`), and the title demo's button presses are timed again.
- Cape flight uses 16-bit gravity (`CapeFlightGravity`, `00D745`), about 15% stronger than the USA bytes. The fall limits are the same.
- In the emulator, holding right gives a top speed of 26 instead of 21, or 46 instead of 37 with the run button. A standing jump with B held
  lasts 46 frames instead of 53 (0.92 s against 0.88 s) and reaches nearly the same height: 63 pixels against 64.
- Jump take-off speeds are not changed (`PlayerJumpSpeeds`). Gravity is instead: 3, 4, 5 and 6 become
  3.45, 4.6, 5.75 and 6.9, so its table needs a fraction byte (before `00D76D`).
- Walking steps are shown for longer at most speeds (`PlayerWalkFrameTime`; E1 adjusts them again).
- One unit of the level timer lasts 35 frames instead of 41 (**tested**; the values at `008D8A` and `008E2D` are one less).
- Dozens of durations are shortened, among them bosses, the goal walk, and generators.
- Two pieces of sprite code that skipped every other frame use a finer pattern (`01CA79`, `02FDE0`).
- The power-up and free-movement developer code is deleted. The rest is still there, unreachable.

## Europe → Europe Rev 1 (E1)

- Sets the 239-line display bit (`SETINI`, `008A79`), then adjusts everything that depended on 224 lines: window
  tables, off-screen tests, and boss arena positions.
- Eight tiles are redrawn in four graphics files: a floor edge (18: `43`, `44`, `53`, `54`), the 96 mark (29: `07`, `08`), and one tile each in 2A (`79`)
  and 2B (`54`). No other graphics, level or sound data differs.
- A save file with all 96 exits is marked with a plain blue 96, without the star that the other versions outside Japan show. **Tested**.
- Drawing a level first clears part of the screen with a small stripe image (`LoadLevelClearStripe`, `05809E`). No other version does this.
- A two-row floor object of the castle tileset (`0DC4C9`) lost its place when its first row ran past the edge of a screen, so the second row was drawn
  one screen too far on. E1 saves and restores the place. In Chocolate Fortress (level `01B`) this puts back the bottom row of the first screen,
  which only the taller picture can show. **Tested**: 16 blocks there are empty in the other five versions.
- An enemy that crosses the water or lava surface below the screen no longer makes a splash (`0191F5`). **Tested** against the other five.
- The fire in Yoshi's House flickers every 8 frames instead of at random (`02F506`).
- One castle tile (`$086`, tileset 1) has its top half no longer flipped upside down (`0DBC99`, `0DBC9D`).
- The unpacker reads back-reference offsets low byte first, as in Japan, and the files are packed to match.

## USA → Nintendo Super System (SS)

- **No saving.** The save routines at `009B80`, `009BA8` and `009BC9` are reduced to a bare `RTL`, and the
  erase-file and file-select screens are replaced by a start-world selector.
- The selector offers seven start worlds. Each has its own list of beaten map levels (`WorldSelectFlags`, `009D99`) and a
  41-byte record of map events and player positions (`WorldSelectMapState`, `009DFD`), copied into the save buffer. **Tested**: the title
  screen lists ZONE 1 to ZONE 7, and each starts with its own map progress.
- The intro message moves on by itself (`05B110` in SS), about 700 frames after it opens. **Tested** by setting the intro flag in
  another level; the USA version waits for a button.
- Once its text is done, a castle scene waits for any button and leaves by itself after 128 frames (`0CCFE4`). The USA version waits for A, B, X or Y
  for as long as it takes, and only after a pause of 208 counts. **Tested**: it left 127 frames after the text; no other version did.
- A Game Over always leads back to the zone menu. The CONTINUE/END window is never opened (`00A0C2`, **tested**) and saved progress is not reloaded (`00A0F3`).
- Start+Select no longer leaves a beaten level; the routine is gone (`00A25B`). **Tested**.
- Holding any button pauses the text of a castle scene (`0CC951`), which prints one block every 32 frames. In the last 32 frames it
  ends the wait instead. **Tested**: 255 frames untouched, 347 with a button held for 120 of them. The USA version ignores buttons here.
- The coloured blocks in the Switch Palace message sit 8 pixels lower (`SwitchMessageBlockXY`; the table holds X and Y).
- Two-player games lose the control for trading lives on the map (`048366`).
- Yoshi's Island 4's second room (level 1BE) loses a message box, and the Switch Palace text no longer says that
  progress is saved. That is the only text change.

## Digital re-releases (JC, UC)

Three colours change, and nothing else. All are blues made lighter and less saturated:

| Offset (U / J) | Original | Re-release |
|---|---|---|
| `00B27A` / `00B21A` | `$4529` | `$5DEF` |
| `00B27C` / `00B21C` | `$59AD` | `$7273` |
| `00B27E` / `00B21E` | `$6610` | `$7ED6` |
