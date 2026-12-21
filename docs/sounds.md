# Songs and sound effects

Each name says what asks for the sound in the USA version's code. Nobody named these by ear, so a name is the *use*, not a
description of the tune. "None found" means no code that requests it was found; see `docs/unused.md`. The ports are explained in
`docs/formats.md`. All numbers are hexadecimal.

## Songs (`MusicPort`, `1DFB`)

The same number means a different song in each of the three banks. `$80` fades the music out.

### Map bank

| Song | Used for |
|---|---|
| 01 | Title screen |
| 02 | Main map |
| 03 | Submap 1 |
| 04 | Submap 2 |
| 05 | Submap 6 |
| 06 | Submap 3 |
| 07 | Submap 4 |
| 08 | The map scene that runs after beating level 18 |
| 09 | Submap 5 |

### Level bank

Songs 01-03, 05-08 and 12 are picked by the level header, with how many live levels pick each one.

| Song | Used for |
|---|---|
| 01 | Header choice 2: 26 levels, such as 005 and 103 |
| 02 | Header choice 0: 44 levels, such as 105 and 106 |
| 03 | Header choice 5: the water levels 00A, 011, 120, 130 and 1C1 |
| 04 | None found; same data as 16 |
| 05 | Header choice 6: boss and Reznor rooms |
| 06 | Header choice 1: mostly underground levels, such as 10A and 10B |
| 07 | Header choice 4: mostly ghost houses, such as 004 and 013 |
| 08 | Header choice 3: mostly castles and fortresses, such as 007 and 101 |
| 09 | Losing a life |
| 0A | Game over |
| 0B | Boss defeated, or the question-mark sphere touched |
| 0C | Goal reached, or a Switch Palace switch pressed |
| 0D | Star power |
| 0E | P-switch, and directional coins |
| 0F | None found; same data as 10 |
| 10 | Keyhole opening |
| 11 | End of the victory pose, as the level closes |
| 12 | Header choice 7: Switch Palaces, 100 and others |
| 13 | End of a castle scene |
| 14 | Bonus game ending |
| 15 | Castle scene |
| 16 | Boss rooms with the `$C1` room setting |
| 17, 18, 19, 1A, 1D | Stages of the Bowser fight |
| 1B, 1C | Princess Peach after the fight |

### Credits bank

Four songs, each listed three times (01/05/09, 02/06/0A and so on).

| Song | Used for |
|---|---|
| 09 | Credits |
| 0A | Yoshi's house, after the credits |
| 0B | All the eggs there have hatched |
| 0C | None found |

## Effects on port 0 (`SoundPort0`, `1DF9`)

| Effect | Used for |
|---|---|
| 01 | Hitting a block or wall that does not give |
| 02 | Bouncing off an enemy without killing it |
| 03 | Kicking a shell or enemy |
| 04 | Getting hurt; entering a pipe |
| 05 | Midway tape; a save menu choice |
| 06 | Yoshi swallowing |
| 07 | Dry Bones collapsing |
| 08 | Enemy killed by a spin jump |
| 09 | Taking off with the cape |
| 0A | Mushroom or flower collected |
| 0B | On/off switch, light switch, P-switch |
| 0C | Carried item turned into a prize at the goal |
| 0D | Cape collected |
| 0E | Swimming stroke; map sprite 3 jumping |
| 0F | Knocked out of cape flight; net door turning |
| 10 | Magic; Reznor's fire; Big Boo and Bowser's Super Mushroom appearing |
| 11, 12 | Pause and unpause |
| 13-19 | Enemies beaten in a row, rising with each one |
| 1A, 1B | None found |
| 1C | Dragon coin |
| 1D | Time running out (requested by the sound program itself) |
| 1E | P-balloon inflating the player |
| 1F | Wall-climbing boss defeated |
| 20 | Yoshi and the tilting-platform boss spitting |
| 21 | Castle shaking; the map scene after level 18 |
| 22, 24 | Castle blowing up; end of that map scene. 24 is only requested by unreachable code, and is the same data as 22 |
| 23 | Big Boo and the pipe boss defeated |
| 25 | Blargg rising |
| 26, 28 | Firework going up, two sizes |
| 27, 29 | Firework bursting, two sizes |
| 2A | Bowser's car flying toward the screen |

## Effects on port 3 (`SoundPort3`, `1DFC`)

| Effect | Used for |
|---|---|
| 01 | Coin; menu choice |
| 02 | Item coming out of a block |
| 03 | Vine coming out of a block; Yoshi carried up by wings |
| 04 | Spin jump; cape swing |
| 05 | 1-up |
| 06 | Fireball thrown; menu cursor |
| 07 | Brick breaking |
| 08 | Springboard and other springy bounces |
| 09 | Heavy landing, explosion, cannon |
| 0A | Egg hatching |
| 0B | Item put in the reserve box |
| 0C | Reserve item dropped |
| 0D | None found; same data as 0C |
| 0E | Scrolling the camera with L or R |
| 0F, 10 | Door opening and closing |
| 11, 12 | Time bonus counting, and its end |
| 13 | Yoshi hit or given wings |
| 14 | None found |
| 15 | Castle destroyed on the map |
| 16 | Map path or castle ruin appearing |
| 17 | Fire breath, flames and lightning strikes on the ground |
| 18 | Thunder |
| 19 | Chuck clapping; bubble popping |
| 1A | Impact in the castle scenes |
| 1B | Step in a castle scene |
| 1C | Switch Palace blocks bursting out over the map |
| 1D | Time running out, as on port 0 |
| 1E | Chuck, every 64 frames in one of its states |
| 1F | Getting on Yoshi; Yoshi growing up |
| 20 | Boss landing in lava |
| 21 | Yoshi's tongue |
| 22 | Message box or map menu opening |
| 23 | Arriving at a map spot; life handed over |
| 24 | P-switch or star power about to run out |
| 25 | Yoshi stomp; bowling ball landing; firework launch |
| 26 | Swooper dropping |
| 27 | Podoboo leaping |
| 28 | Boss hit |
| 29 | Bonus game line; green berry adding time; pipe boss hit |
| 2A | Row of blocks hit in the wrong order; pipe boss decoy hit |
| 2B, 2C | The third firework going up and bursting |
| 2D-34 | Bowser's car flying away, one after another |
