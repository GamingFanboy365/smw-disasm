# Songs and sound effects

Each name says what asks for the sound in the USA version's code, so a name is the *use*, not a description of the
tune. "None found" means no code that requests it was found; see `docs/unused.md`. The ports are explained in
`docs/formats.md`. All song and effect numbers are hexadecimal.

## How these were checked

Every song and effect was played on its own in an emulator (USA version), in a frozen level, on the map or in the credits, and
the output was measured: how long it lasts, its pitch, its loudness, and which speaker it comes from. Nobody listened to
them. The check shows whether a sound's length and shape fit its use; it cannot prove a name. Lengths are in seconds
and are taken from the point where the sound starts to the last audible moment. "Loops" means it repeats until stopped.
Lengths of the long credits songs were not measured, because the scene moves on and changes the song.

## Songs (`MusicPort`, `1DFB`)

The same number means a different song in each of the three banks. `$80` fades the music out.

### Map bank

| Song | Length | Used for |
|---|---|---|
| 01 | loops | Title screen |
| 02 | loops | Main map |
| 03 | loops | Submap 1 |
| 04 | loops | Submap 2 |
| 05 | loops | Submap 6 |
| 06 | loops | Submap 3 |
| 07 | loops | Submap 4 |
| 08 | 6.4 | The map scene that runs after beating level 18 |
| 09 | loops | Submap 5 |

### Level bank

Songs 01-03, 05-08 and 12 are picked by the level header, with how many live levels pick each one.

| Song | Length | Used for |
|---|---|---|
| 01 | loops | Header choice 2: 26 levels, such as 005 and 103 |
| 02 | loops | Header choice 0: 44 levels, such as 105 and 106 |
| 03 | loops | Header choice 5: the water levels 00A, 011, 120, 130 and 1C1 |
| 04 | loops | None found; same data as 16 |
| 05 | loops | Header choice 6: boss and Reznor rooms |
| 06 | loops | Header choice 1: mostly underground levels, such as 10A and 10B |
| 07 | loops | Header choice 4: mostly ghost houses, such as 004 and 013 |
| 08 | loops | Header choice 3: mostly castles and fortresses, such as 007 and 101 |
| 09 | 3.2 | Losing a life |
| 0A | 5.3 | Game over |
| 0B | 8.1 | Boss defeated, or the question-mark sphere touched |
| 0C | 7.5 | Goal reached, or a Switch Palace switch pressed |
| 0D | loops | Star power |
| 0E | loops | P-switch, and directional coins |
| 0F | 2.1 | None found; same data as 10 |
| 10 | 2.1 | Keyhole opening |
| 11 | 0.8 | End of the victory pose, as the level closes |
| 12 | loops | Header choice 7: Switch Palaces, 100 and others |
| 13 | 12.5 | End of a castle scene |
| 14 | 3.0 | Bonus game ending |
| 15 | 4.3 | Castle scene |
| 16 | loops | Boss rooms with the `$C1` room setting |
| 17, 18, 19, 1A, 1D | 5.5, 2.2, loops, loops, 8.3 | Stages of the Bowser fight |
| 1B, 1C | 7.1, 15.8 | Princess Peach after the fight |

### Credits bank

Four songs, each listed three times (01/05/09, 02/06/0A and so on).

| Song | Length | Used for |
|---|---|---|
| 09 | not measured, ends | Credits |
| 0A | 13.9 | Yoshi's house, after the credits |
| 0B | not measured, ends | All the eggs there have hatched |
| 0C | loops | None found |

## Effects on port 0 (`SoundPort0`, `1DF9`)

| Effect | Length | Used for |
|---|---|---|
| 01 | 0.1 | Hitting a block or wall that does not give |
| 02 | 0.3 | Bouncing off an enemy without killing it |
| 03 | 0.1 | Kicking a shell or enemy |
| 04 | 0.7 | Getting hurt; entering a pipe |
| 05 | 0.8 | Midway tape; a save menu choice |
| 06 | 0.5 | Yoshi swallowing |
| 07 | 0.3 | Dry Bones collapsing |
| 08 | 0.5 | Enemy killed by a spin jump |
| 09 | 0.5 | Taking off with the cape |
| 0A | 0.8 | Mushroom or flower collected |
| 0B | 0.2 | On/off switch, light switch, P-switch |
| 0C | 1.1 | Carried item turned into a prize at the goal |
| 0D | 1.0 | Cape collected |
| 0E | 0.3 | Swimming stroke; map sprite 3 jumping |
| 0F | 0.4 | Knocked out of cape flight; net door turning |
| 10 | 0.7 | Magic; Reznor's fire; Big Boo and Bowser's Super Mushroom appearing |
| 11, 12 | 0.5 | Pause and unpause |
| 13-19 | 0.1 | Enemies beaten in a row. The same two notes, a whole tone higher each time |
| 1A, 1B | 0.1 | None found. Two almost identical short, high bursts of noise |
| 1C | 0.3 | Dragon coin |
| 1D | 2.0 | Time running out (requested by the sound program itself, together with 1D on port 3, a second part in the same rhythm) |
| 1E | 0.7 | P-balloon inflating the player |
| 1F | 2.6 | Wall-climbing boss defeated |
| 20 | 0.2 | Yoshi and the tilting-platform boss spitting |
| 21 | loops | Castle shaking; the map scene after level 18. A low rumble that goes on until 22 stops it |
| 22, 24 | silent | Silence: stops effect 21, when the castle collapses and when that map scene ends. 24 is only requested by unreachable code, and is the same data as 22 |
| 23 | 0.3 | Big Boo and the pipe boss defeated |
| 25 | 0.7 | Blargg rising |
| 26, 28 | 0.7 | Firework going up: the same sound from the left speaker and from both |
| 27, 29 | 1.6 | Firework bursting: the same sound from the left speaker and from both |
| 2A | 0.9 | Bowser's car flying toward the screen |

## Effects on port 3 (`SoundPort3`, `1DFC`)

| Effect | Length | Used for |
|---|---|---|
| 01 | 0.4 | Coin; menu choice |
| 02 | 0.4 | Item coming out of a block |
| 03 | 0.7 | Vine coming out of a block; Yoshi carried up by wings |
| 04 | 0.4 | Spin jump; cape swing |
| 05 | 0.5 | 1-up |
| 06 | 0.1 | Fireball thrown; menu cursor |
| 07 | 0.6 | Brick breaking |
| 08 | 0.7 | Springboard and other springy bounces |
| 09 | 0.3 | Heavy landing, explosion, cannon; same data as 10 |
| 0A | 0.5 | Egg hatching |
| 0B | 0.5 | Item put in the reserve box |
| 0C | 0.8 | Reserve item dropped |
| 0D | 0.8 | None found; same data as 0C |
| 0E | 0.4 | Scrolling the camera with L or R |
| 0F, 10 | 1.0, 0.3 | Door opening and closing. 10 is the same data as 09 |
| 11, 12 | loops, 0.3 | Time bonus counting, which repeats until 12 ends it |
| 13 | 0.2 | Yoshi hit or given wings |
| 14 | 0.5 | None found. Two runs of falling notes, then a short rise |
| 15 | 0.5 | Castle destroyed on the map |
| 16 | 0.9 | Map path or castle ruin appearing |
| 17 | 0.8 | Fire breath, flames and lightning strikes on the ground |
| 18 | 2.2 | Thunder |
| 19 | 0.2 | Chuck clapping; bubble popping |
| 1A | 0.9 | Impact in the castle scenes |
| 1B | 0.9 | Step in a castle scene |
| 1C | 0.8 | Switch Palace blocks bursting out over the map |
| 1D | 2.0 | Time running out, as on port 0 |
| 1E | 0.3 | Chuck, every 64 frames in one of its states |
| 1F | 0.5 | Getting on Yoshi; Yoshi growing up |
| 20 | 0.8 | Boss landing in lava |
| 21 | 0.3 | Yoshi's tongue |
| 22 | 0.7 | Message box or map menu opening |
| 23 | 0.1 | Arriving at a map spot; life handed over |
| 24 | 0.9 | P-switch or star power about to run out |
| 25 | 0.1 | Yoshi stomp; bowling ball landing; firework launch |
| 26 | 0.3 | Swooper dropping |
| 27 | 0.1 | Podoboo leaping |
| 28 | 0.3 | Boss hit |
| 29 | 0.4 | Bonus game line; green berry adding time; pipe boss hit |
| 2A | 0.3 | Row of blocks hit in the wrong order; pipe boss decoy hit |
| 2B, 2C | 0.7, 1.6 | The second kind of firework going up and bursting: 26 and 27 from the right speaker |
| 2D-34 | 0.2 | Bowser's car flying away, one after another: one sound moving from the left speaker to the right in eight steps |
